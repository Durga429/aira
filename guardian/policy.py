import yaml
from pathlib import Path

class PolicyGuardrail:
    def __init__(self, policy_path: str = "config/recovery_policy.yaml"):
        self.policy_path = Path(policy_path)
        self.policy = self._load_policy()

    def _load_policy(self):
        if not self.policy_path.exists():
            raise FileNotFoundError(f"Policy file not found: {self.policy_path}")
        with open(self.policy_path, "r") as f:
            return yaml.safe_load(f)

    def validate_action(self, action: str, confidence: float) -> bool:
        """
        Returns True if the action is allowed and confidence is above minimum.
        """
        allowed_actions = self.policy.get("autonomous_actions", [])
        min_confidence = self.policy.get("minimum_confidence", 0.80)

        if action not in allowed_actions:
            return False
        
        if confidence < min_confidence:
            return False
            
        return True
