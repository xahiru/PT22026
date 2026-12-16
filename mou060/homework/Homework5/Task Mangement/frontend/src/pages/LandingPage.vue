<script setup>
import { RouterLink } from 'vue-router'
import Icon from '../components/common/Icon.vue'
import PriorityBadge from '../components/common/PriorityBadge.vue'
import StatusBadge from '../components/common/StatusBadge.vue'
import ThemeToggle from '../components/common/ThemeToggle.vue'
import { authState, homeFor } from '../stores/auth'

const previewTasks = [
  { title: 'Prepare project outline', priority: 'high', status: 'in_progress', due: 'Dec 18' },
  { title: 'Review database notes', priority: 'medium', status: 'todo', due: 'Dec 15' },
  { title: 'Submit the draft', priority: 'low', status: 'completed', due: 'Dec 10' },
]
const features = [
  {
    icon: 'check',
    title: 'Task organization',
    text: 'Create, edit, and filter your own tasks by status and priority.',
  },
  {
    icon: 'flag',
    title: 'Priority management',
    text: 'Mark work as low, medium, or high, and add a due date when it matters.',
  },
  {
    icon: 'calendar',
    title: 'Progress tracking',
    text: 'See what is to do, in progress, and completed from your overview.',
  },
  {
    icon: 'shield',
    title: 'Administrative management',
    text: 'Administrators can review accounts and see aggregate progress, without opening another person\'s tasks.',
  },
]
const steps = [
  { title: 'Create your account', text: 'Register with your name, email, and a password.' },
  { title: 'Organize your tasks', text: 'Add a title, priority, due date, and status.' },
  { title: 'Track your progress', text: 'Use the overview to see what needs attention next.' },
]
</script>

<template>
  <div class="landing">
    <header class="site-header">
      <div class="site-bar">
        <RouterLink class="brand landing-brand" to="/">
          <span class="brand-mark" aria-hidden="true"><Icon name="check" /></span>
          TaskFlow
        </RouterLink>
        <nav class="site-nav" aria-label="Primary">
          <a href="#features">Features</a>
          <a href="#how-it-works">How it works</a>
        </nav>
        <div class="site-actions">
          <ThemeToggle />
          <RouterLink class="btn btn-secondary nav-btn" to="/login">Sign in</RouterLink>
          <RouterLink class="btn nav-btn" to="/register">Get started</RouterLink>
        </div>
      </div>
    </header>

    <main>
      <section class="band">
        <div class="wrap hero">
          <div class="hero-copy">
            <h1>Make progress on what matters.</h1>
            <p>
              Organize your tasks, manage priorities, and keep track of your progress with a workspace designed to keep things simple.
            </p>
            <div class="hero-actions">
              <RouterLink v-if="authState.user" class="btn hero-btn" :to="homeFor()">Open dashboard</RouterLink>
              <template v-else>
                <RouterLink class="btn hero-btn" to="/register">Get started</RouterLink>
                <RouterLink class="btn btn-secondary hero-btn" to="/login">Sign in</RouterLink>
              </template>
            </div>
          </div>

          <div class="preview" aria-label="Sample task layout">
            <div class="chrome">
              <span class="dots" aria-hidden="true"><i></i><i></i><i></i></span>
              <span class="chrome-path">app/tasks</span>
              <span class="chrome-spacer"></span>
            </div>
            <div class="preview-body">
              <aside class="mini-side" aria-hidden="true">
                <div>
                  <p class="mini-brand"><span class="mini-mark"><Icon name="check" /></span> TaskFlow</p>
                  <p class="mini-link"><Icon name="grid" /> Overview</p>
                  <p class="mini-link is-on"><Icon name="check" /> My tasks</p>
                </div>
                <p class="mini-user"><span>QP</span> Quentin Park</p>
              </aside>
              <div class="mini-main">
                <div class="mini-head">
                  <strong>My tasks</strong>
                  <span class="mini-new"><Icon name="plus" /> New task</span>
                </div>
                <table>
                  <thead>
                    <tr>
                      <th>Task</th>
                      <th>Priority</th>
                      <th>Status</th>
                      <th class="num">Due</th>
                    </tr>
                  </thead>
                  <tbody>
                    <tr v-for="task in previewTasks" :key="task.title">
                      <td>{{ task.title }}</td>
                      <td><PriorityBadge :priority="task.priority" /></td>
                      <td><StatusBadge :status="task.status" /></td>
                      <td class="num">{{ task.due }}</td>
                    </tr>
                  </tbody>
                </table>
                <p class="sample-note">Sample layout, not a live account.</p>
              </div>
            </div>
          </div>
        </div>
      </section>

      <section id="features" class="band">
        <div class="wrap">
          <h2>What you can do</h2>
          <div class="feature-strip">
            <article v-for="feature in features" :key="feature.title">
              <Icon :name="feature.icon" />
              <h3>{{ feature.title }}</h3>
              <p>{{ feature.text }}</p>
            </article>
          </div>
        </div>
      </section>

      <section id="how-it-works" class="band">
        <div class="wrap">
          <h2>How it works</h2>
          <ol class="steps">
            <li v-for="(step, index) in steps" :key="step.title">
              <span>{{ String(index + 1).padStart(2, '0') }}</span>
              <h3>{{ step.title }}</h3>
              <p>{{ step.text }}</p>
            </li>
          </ol>
        </div>
      </section>

      <section>
        <div class="wrap cta-wrap">
          <div class="cta">
            <div>
              <h2>Ready to organize your next task?</h2>
              <p>Create an account and keep the work in front of you in one list.</p>
            </div>
            <RouterLink class="btn hero-btn" :to="authState.user ? homeFor() : '/register'">
              {{ authState.user ? 'Open dashboard' : 'Get started' }}
            </RouterLink>
          </div>
        </div>
      </section>
    </main>

    <footer class="site-footer">
      <div class="wrap footer-row">
        <div>
          <strong>TaskFlow</strong>
          <p>A simple workspace for personal tasks and administrator review.</p>
        </div>
        <nav aria-label="Footer">
          <RouterLink to="/login">Sign in</RouterLink>
          <RouterLink to="/register">Create an account</RouterLink>
        </nav>
      </div>
    </footer>
  </div>
</template>

<style scoped>
.landing {
  min-height: 100vh;
  background: var(--color-bg);
}

.site-header {
  position: sticky;
  top: 0;
  z-index: 8;
  height: 56px;
  border-bottom: 1px solid var(--color-border);
  background: var(--color-bg);
}

.site-bar,
.wrap {
  width: min(100% - 32px, 1152px);
  margin: 0 auto;
}

.site-bar {
  height: 56px;
  display: flex;
  align-items: center;
  gap: 24px;
}

.landing-brand {
  height: auto;
  padding: 0;
  border: 0;
  margin-right: auto;
}

.site-nav {
  display: flex;
  align-items: center;
  gap: 24px;
}

.site-nav a,
.site-footer a {
  color: var(--color-text-muted);
  text-decoration: none;
  font-size: 13px;
}

.site-nav a:hover,
.site-footer a:hover {
  color: var(--color-text);
}

.site-actions {
  display: flex;
  align-items: center;
  gap: 8px;
}

.nav-btn {
  min-height: 32px;
  padding: 0 12px;
}

.band {
  border-bottom: 1px solid var(--color-border);
}

.hero {
  display: grid;
  grid-template-columns: minmax(0, 5fr) minmax(0, 7fr);
  gap: 48px;
  align-items: center;
  padding: 80px 0;
}

.hero-copy {
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  gap: 24px;
}

.hero h1 {
  font-size: clamp(36px, 4.4vw, 48px);
  line-height: 1.05;
  font-weight: 600;
  letter-spacing: -0.035em;
  text-wrap: balance;
}

.hero-copy > p,
.cta p,
.site-footer p,
.feature-strip p,
.steps p {
  color: var(--color-text-muted);
}

.hero-copy > p {
  max-width: 42ch;
  font-size: 15px;
  line-height: 1.55;
}

.hero-actions {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
}

.hero-btn {
  min-height: 36px;
  padding: 0 16px;
}

.preview {
  border: 1px solid var(--color-border);
  border-radius: var(--radius-lg);
  background: var(--color-surface);
  overflow: hidden;
}

.chrome {
  height: 36px;
  padding: 0 16px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  border-bottom: 1px solid var(--color-border);
  background: var(--color-bg);
}

.dots {
  display: flex;
  gap: 6px;
  width: 40px;
}

.dots i {
  width: 10px;
  height: 10px;
  border-radius: 999px;
  border: 1px solid var(--color-border-strong);
}

.chrome-path {
  font-family: var(--font-mono);
  font-size: 12px;
  color: var(--color-text-muted);
}

.chrome-spacer {
  width: 40px;
}

.preview-body {
  display: grid;
  grid-template-columns: 168px minmax(0, 1fr);
  min-height: 260px;
}

.mini-side {
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  padding: 12px;
  border-right: 1px solid var(--color-border);
  background: var(--color-bg);
  font-size: 12px;
}

.mini-brand,
.mini-link,
.mini-user,
.mini-new {
  display: flex;
  align-items: center;
  gap: 8px;
}

.mini-brand {
  margin-bottom: 8px;
  padding: 4px 8px;
  font-weight: 500;
}

.mini-mark {
  width: 16px;
  height: 16px;
  border-radius: 4px;
  display: grid;
  place-items: center;
  background: var(--color-primary);
  color: var(--color-on-primary);
}

.mini-mark :deep(.icon),
.mini-link :deep(.icon),
.mini-new :deep(.icon) {
  width: 14px;
  height: 14px;
}

.mini-link {
  padding: 6px 8px;
  border-radius: var(--radius-md);
  color: var(--color-text-muted);
}

.mini-link.is-on {
  background: var(--color-surface-muted);
  color: var(--color-text);
}

.mini-user {
  padding-top: 12px;
  border-top: 1px solid var(--color-border);
  font-weight: 500;
}

.mini-user span {
  width: 24px;
  height: 24px;
  border-radius: 999px;
  display: grid;
  place-items: center;
  border: 1px solid var(--color-border);
  background: var(--color-surface-muted);
  font-size: 10px;
}

.mini-main {
  padding: 16px 20px 12px;
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.mini-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  font-size: 13px;
}

.mini-new {
  height: 28px;
  padding: 0 10px;
  border: 1px solid var(--color-border);
  border-radius: var(--radius-md);
  font-size: 12px;
}

table {
  width: 100%;
  border-collapse: collapse;
  border: 1px solid var(--color-border);
  border-radius: var(--radius-md);
  overflow: hidden;
}

th,
td {
  padding: 8px 12px;
  text-align: left;
  font-size: 12px;
  font-weight: 400;
  border-bottom: 1px solid var(--color-border);
}

th {
  color: var(--color-text-muted);
  font-weight: 500;
  background: var(--color-bg);
}

tr:last-child td {
  border-bottom: 0;
}

.num {
  text-align: right;
  color: var(--color-text-muted);
  font-variant-numeric: tabular-nums;
}

.sample-note {
  margin: 0;
  font-size: 11px;
  color: var(--color-text-muted);
}

.wrap {
  padding: 64px 0;
}

.hero.wrap,
.cta-wrap {
  padding-top: 80px;
  padding-bottom: 80px;
}

.cta-wrap {
  padding-top: 64px;
  padding-bottom: 64px;
}

h2 {
  margin-bottom: 32px;
  font-size: 26px;
  line-height: 1.15;
  font-weight: 600;
  letter-spacing: -0.02em;
}

.feature-strip {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  background: var(--color-surface);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-lg);
  overflow: hidden;
}

.feature-strip article {
  padding: 24px;
  display: flex;
  flex-direction: column;
  gap: 10px;
  border-right: 1px solid var(--color-border);
}

.feature-strip article:last-child {
  border-right: 0;
}

.feature-strip h3,
.steps h3,
.cta h2 {
  font-size: 14px;
  font-weight: 500;
  letter-spacing: 0;
  margin: 0;
}

.feature-strip p,
.steps p {
  font-size: 13px;
  line-height: 1.5;
}

.steps {
  list-style: none;
  padding: 0;
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 24px;
}

.steps li {
  display: flex;
  flex-direction: column;
  gap: 8px;
  padding-top: 20px;
  border-top: 1px solid var(--color-border);
}

.steps span {
  font-family: var(--font-mono);
  font-size: 12px;
  color: var(--color-text-muted);
}

.cta {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 24px;
  padding: 32px;
  background: var(--color-surface);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-lg);
}

.cta h2 {
  margin-bottom: 6px;
}

.site-footer {
  border-top: 1px solid var(--color-border);
}

.footer-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  padding: 32px 0;
}

.footer-row strong {
  display: block;
  font-size: 14px;
  font-weight: 500;
  margin-bottom: 4px;
}

.footer-row nav {
  display: flex;
  gap: 20px;
}

.site-footer a {
  color: var(--color-text);
  text-decoration: underline;
  text-underline-offset: 3px;
}

@media (max-width: 960px) {
  .site-nav { display: none; }
  .hero,
  .feature-strip,
  .steps,
  .cta,
  .footer-row,
  .preview-body {
    grid-template-columns: 1fr;
  }
  .hero { padding: 48px 0; gap: 32px; }
  .mini-side { display: none; }
  .feature-strip article {
    border-right: 0;
    border-bottom: 1px solid var(--color-border);
  }
  .feature-strip article:last-child { border-bottom: 0; }
  .cta { align-items: flex-start; flex-direction: column; }
  .footer-row { align-items: flex-start; flex-direction: column; }
}

@media (prefers-reduced-motion: no-preference) {
  .hero-copy,
  .preview {
    animation: rise var(--motion-normal) var(--ease-enter) both;
  }
  .preview { animation-delay: 80ms; }
}

@keyframes rise {
  from { opacity: 0; transform: translateY(8px); }
  to { opacity: 1; transform: none; }
}
</style>
