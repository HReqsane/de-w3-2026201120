# Qərar Jurnalı — DECISIONS.md

## 1. Dənəvərlik Qərarı
- **Qərar:** `fact_events` cədvəlinin dənəvərliyini 1 götürmə hadisəsi (`event_id`) səviyyəsində saxlamaq.
- **Rədd edilən alternativ:** Aylıq və ya filial-gün üzrə əvvəlcədən aqreqasiya olunmuş fakt cədvəli.
- **Səbəb:** Hadisə səviyyəsində saxlamaq həm aylıq aqreqasiyalara, həm top kitab sıralamalarına, həm də hadisə tarixinə uyğun SCD Tip 2 versiyasının tapılmasına imkan verir.

## 2. Surroqat Açar Qərarı
- **Qərar:** Ölçü cədvəllərində texniki/surroqat açarlardan (`person_key`, `item_key`, `branch_key`, `date_key`) istifadə etmək.
- **Rədd edilən alternativ:** Yalnız təbii açarların (`person_id`, `item_id`, `event_date`) əsas açar kimi istifadə olunması.
- **Səbəb:** Eyni `person_id` üçün SCD Tip 2 çərçivəsində birdən çox tarix aralığı/versiya yarandığından `person_key` unikal versiya açarı kimi zəruridir.

## 3. SCD Tip 2 Qərarı
- **Qərar:** `dim_person` ölçüsündə filial və plan dəyişikliklərini `effective_from`, `effective_to` və `is_current` sütunları ilə SCD Tip 2 olaraq saxlamaq.
- **Rədd edilən alternativ:** SCD Tip 1 (köhnə dəyərin üzərinə yazmaq).
- **Səbəb:** Götürmə hadisəsinin baş verdiyi tarixdə oxucunun hansı filialda olduğunu qorumaq və tarixi gəlir analizini düzgün aparmaq üçün keçmiş vəziyyətlər itirilməməlidir.
