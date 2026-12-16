# AI_USAGE.md

Bu tapşırığın hazırlanmasında süni intellektdən aşağıdakı mərhələlərdə köməkçi kimi istifadə olunub:
- `gen_w3.py` icrasından sonra domen və filialların müəyyənləşdirilməsi və ulduz sxemi strukturunun planlaşdırılması.
- SQLAlchemy ilə cədvəllərin yaradılması, `dim_date` və SCD Tip 2 məntiqinin yazılması və yaranan xətaların (`duckdb` quraşdırma və UTF-8 BOM) aradan qaldırılması.
- `queries/` altındakı analitik SQL sorğularının (`04`, `05a`–`05f`) və `sql_injection_demo.py` nümunəsinin qurulması.

Bütün nəticələr və sorğular lokal mühitdə öz `2026201120` datam üzərində icra edilib, yoxlanılıb və başa düşülən şəkildə izah olunub.
