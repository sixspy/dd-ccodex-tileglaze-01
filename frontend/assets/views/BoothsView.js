const BoothsView = {
  props: ["api"],
  data() { return { items: [], err: "" }; },
  async mounted() {
    try {
      const r = await this.api("/api/mes/booths");
      this.items = r.items || [];
    } catch (e) { this.err = String(e.message || e); }
  },
  template: `
  <section class="mes-table-wrap">
    <table class="mes-data">
      <thead><tr><th>喷釉位</th><th>喷枪对中</th><th>占用</th></tr></thead>
      <tbody>
        <tr v-for="b in items" :key="b.booth_code">
          <td>{{ b.booth_code }}</td>
          <td>{{ b.gun_centered ? "是" : "否" }}</td>
          <td>{{ b.holder || "—" }}</td>
        </tr>
      </tbody>
    </table>
    <p class="err" v-if="err">{{ err }}</p>
  </section>
  `,
};
