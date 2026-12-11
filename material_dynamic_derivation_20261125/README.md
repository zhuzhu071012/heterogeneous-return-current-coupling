# 材料—全长动态耦合推导交付

- DERIVATION.md：完整母方程、有限材料/接头、端口加载、均匀层状TE/TM核、GI极限、重复计数与效率边界。
- symbolic_checks.py / symbolic_checks.json：25项符号恒等核查。仅是代数检查，未做新电磁数值求解。
- GI_original_formula.png：本地Rotgerink正式文第1234页的公式核读图。
- Wedepohl_last_page.png：本地Wedepohl–Wasley1966附录公式核读图。
- manifest.json：本次文件SHA256清单。

旧GI/DG与动态PEC混合代码、旧四板曲线保持原样。本交付不宣称已实现新算法、证明创新、取得数值精度或加速比。所有新电磁数值求解仍应在授权服务器进行；本轮本地仅处理文档、PDF渲染和符号代数。
