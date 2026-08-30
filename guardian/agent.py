import asyncio
import os
import json
from google import genai
from google.genai import types
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from guardian.models import DiagnosisResponse
from guardian.policy import PolicyGuardrail
from guardian.audit import AuditTrail
from guardian.recovery import RecoveryExecutor

api_key = os.environ.get("GEMINI_API_KEY")
if not api_key:
    raise ValueError("GEMINI_API_KEY missing")

client = genai.Client(api_key=api_key)
audit = AuditTrail()
policy = PolicyGuardrail()
recovery = RecoveryExecutor()

async def run_investigation(dag_id: str, task_id: str, run_id: str, scenario: str):
    audit.log_event(dag_id, task_id, run_id, "DETECTED", {"scenario": scenario})
    
    server_script = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'mcp_server', 'server.py'))
    server_params = StdioServerParameters(command="python", args=[server_script])

    audit.log_event(dag_id, task_id, run_id, "INVESTIGATING", {"message": "Connecting to MCP server"})
    
    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            
            mcp_tools = await session.list_tools()
            gemini_tools = []
            
            for t in mcp_tools.tools:
                props = t.inputSchema.get("properties", {})
                req = t.inputSchema.get("required", [])
                
                gemini_tools.append(
                    types.Tool(
                        function_declarations=[
                            types.FunctionDeclaration(
                                name=t.name,
                                description=t.description or "",
                                parameters=types.Schema(
                                    type=types.Type.OBJECT,
                                    properties={k: types.Schema(type=types.Type.STRING) for k in props.keys()},
                                    required=req
                                )
                            )
                        ]
                    )
                )

            system_instruction = (
                "You are Airflow Guardian, an AI self-healing agent. "
                "Investigate the Airflow task failure by calling the provided MCP tools. "
                f"Context: dag_id='{dag_id}', task_id='{task_id}', run_id='{run_id}', scenario='{scenario}'. "
                "Gather logs, check runtimes, and check data volumes before making a decision. "
                "Output must match the DiagnosisResponse schema."
            )

            chat = client.chats.create(
                model="gemini-2.5-flash",
                config=types.GenerateContentConfig(
                    system_instruction=system_instruction,
                    tools=gemini_tools,
                    temperature=0.1
                )
            )

            prompt = "The task failed. Investigate using your tools and provide a diagnosis."
            
            turn_count = 0
            while turn_count < 10:
                turn_count += 1
                response = chat.send_message(prompt)
                
                if response.function_calls:
                    for fn_call in response.function_calls:
                        tool_name = fn_call.name
                        args_dict = {k: v for k, v in fn_call.args.items()}
                        
                        mcp_result = await session.call_tool(tool_name, args_dict)
                        text_result = "\\n".join([c.text for c in mcp_result.content if c.type == 'text'])
                        
                        prompt = [types.Part.from_function_response(
                            name=tool_name,
                            response={"result": text_result}
                        )]
                else:
                    break

            audit.log_event(dag_id, task_id, run_id, "DIAGNOSED", {"message": "Finalizing JSON response from AI"})
            
            final_prompt = (
                "Based on the evidence, output ONLY a valid JSON object matching the DiagnosisResponse schema. "
                "Schema: {classification: str, confidence: float, evidence: list[str], recommended_action: str, reasoning: str}"
            )
            
            final_response = chat.send_message(
                final_prompt,
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    response_schema=DiagnosisResponse
                )
            )
            
            try:
                diagnosis = DiagnosisResponse.model_validate_json(final_response.text)
                audit.log_event(dag_id, task_id, run_id, "DECISION", diagnosis.model_dump())
            except Exception as e:
                audit.log_event(dag_id, task_id, run_id, "ESCALATED", {"error": "Invalid AI output format", "raw": final_response.text})
                return
            
            is_valid = policy.validate_action(diagnosis.recommended_action, diagnosis.confidence)
            if not is_valid:
                audit.log_event(dag_id, task_id, run_id, "ESCALATED", {"reason": "Policy check failed for action or confidence"})
                return
            
            audit.log_event(dag_id, task_id, run_id, "RECOVERY", {"action": diagnosis.recommended_action})
            success = recovery.execute_action(diagnosis.recommended_action, dag_id, task_id, run_id)
            
            if success:
                audit.log_event(dag_id, task_id, run_id, "VERIFICATION", {"status": "success"})
                audit.log_event(dag_id, task_id, run_id, "SELF_HEALED", {"message": "Pipeline recovered successfully"})
            else:
                audit.log_event(dag_id, task_id, run_id, "ESCALATED", {"reason": "Recovery action failed"})

if __name__ == "__main__":
    asyncio.run(run_investigation("self_healing_demo", "extract_data", "test_run", "API_FAILURE"))
