document.addEventListener("DOMContentLoaded", () => {
    const triggerBtn = document.getElementById("trigger-btn");
    const scenarioSelect = document.getElementById("scenario-select");
    const timeline = document.getElementById("timeline");
    const aiDetails = document.getElementById("ai-details");
    const currentStatusLabel = document.getElementById("current-status");

    let pollInterval = null;
    let lastSeenEvents = 0;

    triggerBtn.addEventListener("click", async () => {
        const scenario = scenarioSelect.value;
        triggerBtn.disabled = true;
        triggerBtn.textContent = "Triggering...";

        // Reset UI
        timeline.innerHTML = "";
        aiDetails.innerHTML = "Waiting for AI analysis...";
        aiDetails.className = "empty-state";
        currentStatusLabel.className = "status-badge";
        currentStatusLabel.textContent = "PENDING";
        lastSeenEvents = 0;

        try {
            await fetch(`/api/trigger?scenario=${scenario}`, { method: "POST" });
            startPolling();
        } catch (e) {
            console.error("Failed to trigger agent", e);
            triggerBtn.disabled = false;
            triggerBtn.textContent = "Trigger Agent";
        }
    });

    function startPolling() {
        if (pollInterval) clearInterval(pollInterval);
        pollInterval = setInterval(fetchEvents, 1000);
    }

    async function fetchEvents() {
        try {
            const res = await fetch("/api/events?limit=20");
            const data = await res.json();
            
            // Events come back descending (newest first). Let's sort them ascending.
            const events = data.sort((a, b) => new Date(a.timestamp) - new Date(b.timestamp));
            
            if (events.length > lastSeenEvents) {
                // New events arrived
                for (let i = lastSeenEvents; i < events.length; i++) {
                    addEventToTimeline(events[i]);
                    updateAiPanelIfDecision(events[i]);
                    updateCurrentStatus(events[i].status);
                }
                lastSeenEvents = events.length;

                // Stop polling if we reached a terminal state
                const lastStatus = events[events.length - 1].status;
                if (["SELF_HEALED", "ESCALATED"].includes(lastStatus)) {
                    clearInterval(pollInterval);
                    triggerBtn.disabled = false;
                    triggerBtn.textContent = "Trigger Agent";
                }
            }
        } catch (e) {
            console.error("Error fetching events", e);
        }
    }

    function addEventToTimeline(event) {
        const div = document.createElement("div");
        div.className = `timeline-item ${event.status}`;
        
        const time = new Date(event.timestamp).toLocaleTimeString();
        
        let detailsHtml = "";
        if (event.details) {
            if (event.status === "INVESTIGATING" && event.details.message) {
                detailsHtml = `<div class="timeline-details">${event.details.message}</div>`;
            } else if (event.status === "DECISION") {
                detailsHtml = `<div class="timeline-details">AI recommended: ${event.details.recommended_action}</div>`;
            } else if (event.status === "RECOVERY") {
                detailsHtml = `<div class="timeline-details">Executing: ${event.details.action}</div>`;
            }
        }

        div.innerHTML = `
            <div class="timeline-time">${time}</div>
            <div class="timeline-status ${event.status}">${event.status.replace(/_/g, ' ')}</div>
            ${detailsHtml}
        `;
        timeline.appendChild(div);
        
        // Auto scroll timeline (not strictly necessary if grid expands, but good)
        div.scrollIntoView({ behavior: "smooth", block: "end" });
    }

    function updateAiPanelIfDecision(event) {
        if (event.status === "DECISION" && event.details) {
            const d = event.details;
            aiDetails.className = "ai-details-content";
            
            const evidenceItems = (d.evidence || []).map(e => `<li>${e}</li>`).join("");
            const confidencePct = Math.round(d.confidence * 100);
            
            aiDetails.innerHTML = `
                <div class="diagnosis-prop">
                    <span>Classification</span>
                    <div><strong>${d.classification}</strong></div>
                </div>
                <div class="diagnosis-prop">
                    <span>Confidence</span>
                    <div>${confidencePct}%</div>
                    <div class="confidence-bar">
                        <div class="confidence-fill" style="width: 0%"></div>
                    </div>
                </div>
                <div class="diagnosis-prop">
                    <span>Evidence</span>
                    <ul class="evidence-list">${evidenceItems}</ul>
                </div>
                <div class="diagnosis-prop">
                    <span>Reasoning</span>
                    <div><em>"${d.reasoning}"</em></div>
                </div>
                <div class="diagnosis-prop">
                    <span>Recommended Action</span>
                    <div style="color: var(--accent); font-weight: 600;">${d.recommended_action}</div>
                </div>
            `;

            // Trigger animation on confidence bar
            setTimeout(() => {
                const fill = aiDetails.querySelector('.confidence-fill');
                if (fill) fill.style.width = `${confidencePct}%`;
            }, 100);
        }
    }

    function updateCurrentStatus(status) {
        currentStatusLabel.textContent = status;
        currentStatusLabel.className = `status-badge ${status}`;
    }
});
