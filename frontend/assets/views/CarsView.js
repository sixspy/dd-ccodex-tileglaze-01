const CarsView = {
  props: ["api"],
  data() { return { items: [], err: "" }; },
  async mounted() {
    try {
      const r = await this.api("/api/mes/cars");
      this.items = r.items || [];
    } catch (e) { this.err = String(e.message || e); }
  },
  template: `
  <section class="mes-table-wrap">
    <table class="mes-data">
      <thead><tr><th>窑车号</th><th>已清扫</th><th>窑压正常</th><th>装车态</th><th>备注</th></tr></thead>
      <tbody>
        <tr v-for="c in items" :key="c.car_no">
          <td>{{ c.car_no }}</td>
          <td>{{ c.cleaned ? "是" : "否" }}</td>
          <td>{{ c.pressure_ok ? "是" : "否" }}</td>
          <td>{{ c.load_status }}</td>
          <td>{{ c.sweep_note }}</td>
        </tr>
      </tbody>
    </table>
    <p class="err" v-if="err">{{ err }}</p>
  </section>
  `,
};
