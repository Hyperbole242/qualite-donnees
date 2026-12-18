CSS = """
:root { --bleu:#1e3a8a; --gris:#64748b; --fond:#f1f5f9; }
* { box-sizing: border-box; }
body { margin:0; font-family:'Segoe UI', Roboto, Arial, sans-serif;
       background:var(--fond); color:#0f172a; }
header { background:linear-gradient(135deg,#1e3a8a,#3b82f6); color:white;
         padding:40px 20px; text-align:center; }
header h1 { margin:0 0 8px; font-size:30px; }
header p { margin:0; opacity:.85; }
main { max-width:1000px; margin:0 auto; padding:24px 16px 60px; }
section { background:white; border-radius:14px; padding:24px;
          margin-bottom:24px; box-shadow:0 2px 8px rgba(15,23,42,.07); }
h2 { margin-top:0; color:var(--bleu); border-left:5px solid #3b82f6;
     padding-left:12px; font-size:20px; }
.cartes { display:grid; gap:14px;
          grid-template-columns:repeat(auto-fit,minmax(180px,1fr)); }
.carte { background:#f8fafc; border-radius:12px; padding:16px;
         border-top:4px solid #3b82f6; }
.carte .n { font-size:30px; font-weight:700; color:var(--bleu); }
.carte .l { font-size:13px; color:var(--gris); margin-top:4px; }
.carte.rouge { border-top-color:#dc2626; } .carte.rouge .n { color:#dc2626; }
.carte.vert { border-top-color:#16a34a; } .carte.vert .n { color:#16a34a; }
.carte.orange { border-top-color:#ea580c; } .carte.orange .n { color:#ea580c; }
img { max-width:100%; display:block; margin:10px auto 20px; }
.scroll { max-height:520px; overflow:auto; border:1px solid #e2e8f0;
          border-radius:8px; }
table.journal { border-collapse:collapse; width:100%; font-size:13px; }
.journal th { position:sticky; top:0; background:var(--bleu); color:white;
              text-align:left; padding:10px; }
.journal td { padding:8px 10px; border-bottom:1px solid #e2e8f0; }
.journal tr:nth-child(even) td { background:#f8fafc; }
.journal tr:hover td { background:#e0e7ff; }
.badge { color:white; padding:3px 10px; border-radius:999px;
         font-size:12px; white-space:nowrap; }
.vide { color:#94a3b8; }
footer { text-align:center; color:var(--gris); font-size:13px; padding:20px; }
@media print { header { background:#1e3a8a; } .scroll { max-height:none; } }
"""