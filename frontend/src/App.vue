<script setup lang="ts">
import { onMounted, ref } from "vue";

const API = import.meta.env.VITE_API_URL;

interface Investigation {
  thread_id: string;
  incident_description: string;
  status: string;
  created_at: string;
  report?: {
    summary: string;
    observed_symptoms: string[];
    root_cause: string;
    confidence: string;
    evidence: {
      source: string;
      observation: string;
      supports_hypothesis: boolean;
    }[];
    recommended_actions: string[];
    unresolved_questions: string[];
  } | null;
  remediation_plan?: {
    actions: string[];
    approval_status: string;
  } | null;
}

const investigations = ref<Investigation[]>([]);
const current = ref<Investigation | null>(null);
const incident = ref("");
const loading = ref(false);
const error = ref("");

async function loadHistory() {
  try {
    const response = await fetch(`${API}/api/v1/investigations/`);
    if (!response.ok) throw new Error("Could not load investigation history");
    investigations.value = await response.json();
  } catch (err) {
    error.value = err instanceof Error ? err.message : "Something went wrong";
  }
}

async function loadInvestigation(threadId: string) {
  loading.value = true;
  error.value = "";

  try {
    const response = await fetch(`${API}/api/v1/investigations/${threadId}`);

    if (!response.ok) throw new Error("Could not load investigation");

    current.value = await response.json();
  } catch (err) {
    error.value = err instanceof Error ? err.message : "Something went wrong";
  } finally {
    loading.value = false;
  }
}

function newInvestigation() {
  current.value = null;
  incident.value = "";
  error.value = "";
}

async function startInvestigation() {
  if (incident.value.trim().length < 20) {
    error.value = "Please provide at least 20 characters.";
    return;
  }

  loading.value = true;
  error.value = "";

  try {
    const response = await fetch(`${API}/api/v1/investigations/`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ incident: incident.value }),
    });

    if (!response.ok) throw new Error("Investigation failed");

    const result = await response.json();

    await loadHistory();
    await loadInvestigation(result.thread_id);
  } catch (err) {
    error.value = err instanceof Error ? err.message : "Something went wrong";
  } finally {
    loading.value = false;
  }
}

async function submitApproval(approved: boolean) {
  if (!current.value) return;

  loading.value = true;
  error.value = "";

  try {
    const response = await fetch(
      `${API}/api/v1/investigations/${current.value.thread_id}/approval`,
      {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ approved }),
      },
    );

    if (!response.ok) throw new Error("Could not submit approval");

    await loadHistory();
    await loadInvestigation(current.value.thread_id);
  } catch (err) {
    error.value = err instanceof Error ? err.message : "Something went wrong";
  } finally {
    loading.value = false;
  }
}

onMounted(loadHistory);
</script>

<template>
  <div class="app">
    <aside class="sidebar">
      <div class="sidebar-header">
        <span>INCIDENT_IQ</span>
        <button class="new-button" @click="newInvestigation">+ New</button>
      </div>

      <div class="history">
        <p class="muted">INVESTIGATION HISTORY</p>

        <button v-for="item in investigations" :key="item.thread_id" class="history-item"
          :class="{ active: current?.thread_id === item.thread_id }" @click="loadInvestigation(item.thread_id)">
          <span>{{ item.incident_description.slice(0, 48) }}...</span>
          <small>{{ item.status }}</small>
        </button>

        <p v-if="investigations.length === 0" class="muted">
          No investigations yet.
        </p>
      </div>
    </aside>

    <main class="main">
      <header>
        <span>INCIDENT INVESTIGATION</span>
        <span class="muted">AI-POWERED SRE ASSISTANT</span>
      </header>

      <p v-if="error" class="error">{{ error }}</p>
      <p v-if="loading" class="muted">Processing...</p>

      <section v-if="!current" class="composer">
        <h2>Investigate an incident</h2>
        <p class="muted">Describe the symptoms and affected service.</p>

        <textarea v-model="incident" placeholder="Payment service is experiencing elevated latency..." rows="6" />

        <button class="primary-button" :disabled="loading" @click="startInvestigation">
          Investigate →
        </button>
      </section>

      <section v-else-if="current.report" class="report">
        <div class="report-heading">
          <div>
            <p class="muted">INVESTIGATION REPORT</p>
            <h2>{{ current.incident_description }}</h2>
          </div>
          <span class="status">{{ current.status }}</span>
        </div>

        <div class="report-section">
          <h3>Summary</h3>
          <p>{{ current.report.summary }}</p>
        </div>

        <div class="report-section">
          <h3>Root cause</h3>
          <p>{{ current.report.root_cause }}</p>
          <small>Confidence: {{ current.report.confidence }}</small>
        </div>

        <div class="report-section">
          <h3>Observed symptoms</h3>
          <ul>
            <li v-for="item in current.report.observed_symptoms" :key="item">
              {{ item }}
            </li>
          </ul>
        </div>

        <div class="report-section">
          <h3>Evidence</h3>
          <div v-for="(item, index) in current.report.evidence" :key="index" class="evidence">
            <strong>{{ item.source }}</strong>
            <p>{{ item.observation }}</p>
            <small>
              {{
                item.supports_hypothesis
                  ? "Supports root cause"
                  : "Does not support root cause"
              }}
            </small>
          </div>
        </div>

        <div class="report-section">
          <h3>Recommended actions</h3>
          <ul>
            <li v-for="item in current.report.recommended_actions" :key="item">
              {{ item }}
            </li>
          </ul>
        </div>

        <div v-if="current.report.unresolved_questions?.length" class="report-section">
          <h3>Unresolved questions</h3>
          <ul>
            <li v-for="item in current.report.unresolved_questions" :key="item">
              {{ item }}
            </li>
          </ul>
        </div>

        <div v-if="current.remediation_plan?.approval_status === 'pending'" class="approval">
          <h3>Remediation approval required</h3>
          <ul>
            <li v-for="action in current.remediation_plan.actions" :key="action">
              {{ action }}
            </li>
          </ul>

          <div class="actions">
            <button class="primary-button" :disabled="loading" @click="submitApproval(true)">
              Approve
            </button>
            <button class="secondary-button" :disabled="loading" @click="submitApproval(false)">
              Reject
            </button>
          </div>
        </div>

        <div v-else-if="current.remediation_plan" class="report-section">
          <h3>Remediation {{ current.remediation_plan.approval_status }}</h3>
        </div>
      </section>

      <section v-else-if="current" class="report-section">
        <h2>Investigation in progress</h2>
        <p class="muted">Status: {{ current.status }}</p>
      </section>
    </main>
  </div>
</template>
