# Həftə 3 Hesabatı — Ulduz Sxemi və Analitik SQL (`2026201120`)

## 1. Domen və Dənəvərlik
- **Domen:** `kitabxana` (`oxucu`, `kitab`, `götürmə`), filiallar: `Nərimanov`, `Yasamal`, `Xətai`.
- **Biznes prosesi:** `800` oxucu (`standart` və ya `premium`) və `300` kitab (`A`–`D` kateqoriyaları) üzrə `2026-01-01`–`2026-11-28` aralığında `25,000` kitab götürmə hadisəsi qeydə alınır. `changes` cədvəlindəki `60` dəyişiklik qeydi oxucuların filial və plan dəyişikliklərini tarixə görə saxlayır.
- **Fakt cədvəlinin dənəvərliyi:** `fact_events` cədvəlində 1 sətir bir oxucunun müəyyən tarixdə, müəyyən filialda və müəyyən kitab üzrə qeydə alınmış bir götürmə hadisəsini ifadə edir.

## 2. Cədvəllər və Sətir Sayları
- `dim_date`: `332` sətir
- `dim_branch`: `3` sətir
- `dim_item`: `300` sətir
- `dim_person` (SCD Tip 2): `850` sətir
- `fact_events`: `25,000` sətir

## 3. Əsas Analitik Nəticələr
- **SCD Tip 2 versiyaları:** `oxucu_15` (`person_id = 15`) tarixçəsində `2026-01-01`–`2026-06-30` dövründə `Xətai`, `2026-07-01`-dən etibarən isə `Nərimanov` filialı (`is_current = 1`) qeydə alınıb.
- **SCD 2 vs SCD 1 gəlir fərqi:** Tarixi filial (`SCD 2`) ilə oxucunun cari filialı (`SCD 1`) üzrə gəlir bölgüsü fərqlənir (`Nərimanov`: `-8360.8`, `Xətai`: `6917.56`, `Yasamal`: `1443.24`). Bu fərq o deməkdir ki, tarixi fəaliyyət hesabatlarında SCD 2, mövcud müştəri portfeli/filial sahibliyi hesabatlarında isə SCD 1 yanaşması daha uyğundur.
- **İndeks təsiri:** `idx_fact_events_person_date` indeksindən sonra sorğu planı tam cədvəl skanından (`SCAN TABLE fact_events`) indeks axtarışına (`SEARCH TABLE fact_events USING INDEX idx_fact_events_person_date`) keçdi.
- **SQL Injection:** Sətir birləşdirmədə `' OR '1'='1` bütün sətirləri açır, parametrli sorğuda isə təhlükəsiz şəkildə parametr kimi emal olunur.

## 4. Maraqlı Məsləhətlərdən Öyrəndiklərim
- İndeks yaratmadan əvvəl və sonra sorğu planını müqayisə etmək (`EXPLAIN QUERY PLAN`) filtrləmə və qruplaşdırma zamanı bazanın oxuma üsulunun necə dəyişdiyini aydın göstərir.
- Parametrli sorğular istifadə etmək həm təhlükəsizlik (`SQL injection` riskinin qarşısını almaq), həm də sorğu planının sabit və proqnozlaşdırılan qalması baxımından vacibdir.
