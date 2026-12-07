const { createApp } = Vue;
const LINE = "tileglaze";

createApp({
  data() {
    return {
      token: localStorage.getItem(LINE + "_token") || "",
      user: null,
      tab: "登录",
      tabs: ["淋釉批次", "窑车", "回收釉", "喷釉位"],
    };
  },
  methods: {
    async api(path, opts = {}) {
      const headers = Object.assign({ "Content-Type": "application/json" }, opts.headers || {});
      if (this.token) headers["X-Token"] = this.token;
      const res = await fetch(path, Object.assign({}, opts, { headers }));
      const data = await res.json().catch(() => ({}));
      if (!res.ok) throw new Error(data.error || data.detail || res.statusText);
      return data;
    },
    onLogin(payload) {
      this.token = payload.token;
      this.user = payload.user;
      localStorage.setItem(LINE + "_token", this.token);
      this.tab = "淋釉批次";
    },
    logout() {
      this.token = "";
      this.user = null;
      localStorage.removeItem(LINE + "_token");
      this.tab = "登录";
    },
  },
  template: `
  <div class="app-shell">
    <header class="top-bar" v-if="token">
      <h1>瓷砖施釉窑台 MES</h1>
      <p class="meta">应用开发 · 全栈 · 淋釉克重 / 窑压升温 / 色差样 · {{ user && user.display_name }}</p>
    </header>
    <nav class="nav-tabs" v-if="token">
      <button v-for="t in tabs" :key="t" :class="{ active: tab === t }" @click="tab = t">{{ t }}</button>
      <button style="margin-left:auto" @click="logout">退出</button>
    </nav>
    <main class="main-pad">
      <LoginView v-if="!token" @logged-in="onLogin" :api="api" />
      <MesRunsView v-else-if="tab === '淋釉批次'" :api="api" />
      <CarsView v-else-if="tab === '窑车'" :api="api" />
      <ReclaimView v-else-if="tab === '回收釉'" :api="api" />
      <BoothsView v-else-if="tab === '喷釉位'" :api="api" />
    </main>
  </div>
  `,
  components: { LoginView, MesRunsView, CarsView, ReclaimView, BoothsView },
}).mount("#app");
