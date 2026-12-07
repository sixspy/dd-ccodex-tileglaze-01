# tileglaze 切口与空桩对照

路径：`backend/mes/cut_hooks/`

| # | 模块 | 切口 |
| --- | --- | --- |
| 01 | `visc_glaze_stub` | 釉浆粘度未达禁开淋釉 |
| 02 | `delta_sign_stub` | 色差样未回禁盖窑后合格 |
| 03 | `gun_center_stub` | 喷枪未对中禁记湿釉克重 |
| 04 | `glaze_seal_stub` | 窑车结批后禁改釉方点 |
| 05 | `scale_empty_stub` | 克重秤空读禁用估算顶替 |
| 06 | `pressure_heat_stub` | 窑压反馈断禁开升温段 |
| 07 | `car_race_stub` | 同窑车双路抢装车 |
| 08 | `trial_tile_stub` | 试样砖被调度标成可售批次 |
| 09 | `dual_tile_stub` | 出窑缺粘度加色差双戳 |
| 10 | `mis_glaze_stub` | 错釉须整车退回或影子扣留择一 |
| 11 | `delta_prefill_stub` | 合格未盖前色差栏禁预填 |
| 12 | `pail_line_stub` | 釉桶号跨线错挂致错源 |
| 13 | `booth_race_stub` | 双请求抢喷釉位 |
| 14 | `wet_align_stub` | 淋釉克重与回收釉须同笔对齐 |
| 15 | `clean_next_stub` | 窑车未清扫禁装下一车 |

API：`GET /api/mes/stubs`、`GET /api/mes/cut_hooks/<模块名>`

生成器：`ops/scripts/_gen_tileglaze_mes.py`（母仓从零骨架；禁止邻仓拷贝目录）。
