# Qərar jurnalı

## 1. Fakt dənəvərliyi
- **Qərar:** Fakt cədvəlinin dənəvərliyini bir `event_id` üçün bir qeyd kimi müəyyən etdik.
- **Rədd edilən alternativ:** Faktı ay və filial səviyyəsində əvvəlcədən aqreqasiya etmək.
- **Səbəb:** 25,000 hadisə ədədini saxlayan bu grain, element, şəxs, tarix və filial fərqlərini itirmədən SQL sorğularını mümkündür edir.

## 2. Surroqat açar
- **Qərar:** Ölçülərdə `INTEGER` surroqat açarları və fakta xarici açarlar istifadə etdik.
- **Rədd edilən alternativ:** Biznes açarlarını birbaşa fakta yazmaq.
- **Səbəb:** Surroqat açarlar SCD 2 versiyalarını və dim cədvəllərinin dəyişən məlumatını faktla birləşməyə imkan verir.

## 3. SCD tipi
- **Qərar:** `dim_person` üçün SCD 2 tətbiq etdik; dəyişiklik vaxtı `effective_from/effective_to/is_current` ilə yazıldı.
- **Rədd edilən alternativ:** Yalnız cari filial və planı saxlayan SCD 1.
- **Səbəb:** Tarixi filial və planın hadisə tarixinə görə necə görünməsi tələb olunur; SCD 1 yalnız cari rejimi göstərir.

## 4. Eyni tarixdə dəyişiklik
- **Qərar:** Hər şəxs və dəyişiklik tarixindən yalnız son dəyişiklik versiyası qəbul edildi.
- **Rədd edilən alternativ:** Eyni tarixdə birdən çox versiya yaratmaq.
- **Səbəb:** `dim_person(person_id,effective_from)` unikallıq məhdudiyyəti buna imkan vermir; generator 43-53 dəyişiklik sətri yarada və uyğun tarixdə təkrarlana bilər.
