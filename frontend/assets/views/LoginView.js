const LoginView = {
  props: ["api"],
  data() { return { username: "glaze01", password: "glaze01", err: "" }; },
  methods: {
    async submit() {
      this.err = "";
      try {
        const r = await this.api("/api/login", {
          method: "POST",
          body: JSON.stringify({ username: this.username, password: this.password }),
        });
        this.$emit("logged-in", r);
      } catch (e) { this.err = String(e.message || e); }
    },
  },
  template: `
  <section class="login-card">
    <h2>施釉线席位登录</h2>
    <label>工号<input v-model="username" /></label>
    <label>口令<input v-model="password" type="password" /></label>
    <button @click="submit">进入 MES</button>
    <p class="err" v-if="err">{{ err }}</p>
  </section>
  `,
};
