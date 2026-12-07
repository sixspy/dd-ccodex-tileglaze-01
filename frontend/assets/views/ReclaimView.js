const ReclaimView = {
  props: ["api"],
  data() { return { items: [], q: "", err: "" }; },
  methods: {
    async load() {
      try {
        const r = await this.api("/api/mes/reclaim?q=" + encodeURIComponent(this.q));
        this.items = r.items || [];
      } catch (e) { this.err = String(e.message || e); }
    },
  },
  async mounted() { await this.load(); },
  template: `
  <section>
    <div class="mes-filter-bar">
      <label>桶号/批号<input v-model="q" /></label>
      <button @click="load">查询回收釉</button>
    </div>
    <div class="mes-table-wrap">
    <table class="mes-data">
      <thead><tr><th>回收批号</th><th>桶号</th><th>线别</th><th>湿釉g</th><th>回收g</th><th>已对齐</th></tr></thead>
      <tbody>
        <tr v-for="b in items" :key="b.batch_no">
          <td>{{ b.batch_no }}</td>
          <td>{{ b.pail_no }}</td>
          <td>{{ b.line_code }}</td>
          <td>{{ b.wet_g }}</td>
          <td>{{ b.reclaim_g }}</td>
          <td>{{ b.aligned ? "是" : "否" }}</td>
        </tr>
      </tbody>
    </table>
  </section>
  `,
};
