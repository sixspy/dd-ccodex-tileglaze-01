const BoothsView = {
  props: ["api"],
  data() { return { items: [], mutex: [], err: "" }; },
  async mounted() {
    try {
      const [b, m] = await Promise.all([
        this.api("/api/mes/booths"),
        this.api("/api/mes/mutex"),
      ]);
      this.items = b.items || [];
      this.mutex = m.items || [];
    } catch (e) { this.err = String(e.message || e); }
  },
  methods: {
    busy(b) { return !!(b.holder && b.holder.length); },
    lockFor(code) {
      return this.mutex.find((x) => x.lock_name === "booth:" + code) || null;
    },
  },
  template: `
  <section class="mes-table-wrap">
    <table class="mes-data">
      <thead>
        <tr><th>喷釉位</th><th>喷枪对中</th><th>占用</th><th>持扳手者</th><th>最近互斥痕</th></tr>
      </thead>
      <tbody>
        <tr v-for="b in items" :key="b.booth_code">
          <td>{{ b.booth_code }}</td>
          <td>{{ b.gun_centered ? "已对中" : "未对中" }}</td>
          <td>
            <span :class="busy(b) ? 'booth-busy' : 'booth-free'">
              {{ busy(b) ? "占用" : "空闲" }}
            </span>
          </td>
          <td>{{ b.holder || "—" }}</td>
          <td>
            <template v-if="lockFor(b.booth_code)">
              胜 {{ lockFor(b.booth_code).winner }} / 拒 {{ lockFor(b.booth_code).loser }}
            </template>
            <template v-else>—</template>
          </td>
        </tr>
      </tbody>
    </table>
    <p class="err" v-if="err">{{ err }}</p>
  </section>
  `,
};
