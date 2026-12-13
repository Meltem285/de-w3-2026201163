# Həftə 3 — Hesabat

**Tələbə ID:** 2026201163 · **Domen:** onlayn kurs · **Filiallar:** Nəsimi, Yasamal, Xətai

## Biznes proses və dənəvərlik
Tələbələr kurslara qeydiyyat verir; hər qeydiyyat müəyyən filialda müəyyən kursla əlaqəli olacaq və `quantity` ödənilmiş kurs sayını göstərir. Fakt gəliri kurs `price × quantity` kimi hesablanır. Fakt dənəvərliyi bir `event_id` üzrə bir qeydidir.

## Nəticələr
- **Cədvəllər:** dim_date 334, dim_branch 3, dim_item 300, dim_person 856, fact_event 25,000.
- **(a) Aylıq filial:** Yanvar ayında Nəsimi 710 hadisə/35,324.30, Xətai 761 hadisə/39,437.05, Yasamal 760 hadisə/38,348.40 gəlir göstərir.
- **(b) Top-3:** Yanvarda kurs 215 1,274.28, kurs 253 1,094.17, kurs 123 1,065.69 gəlirlə birinci üçdədir. DENSE_RANK seçildi; bərabər gəlirdə eyni dərəcə verilər, nəticədə sıralama boşluqsuz olur.
- **(c) Aylıq artım:** Nəsimi yanvardan fevrala 15.03%, martda isə fevraldan -7.13% dəyişib.
- **(d) İstifadə olunmamış element:** 0 kurs heç olmasa bir faktla qoşulmamışdır; anti-join boş nəticə verir.
- **(e) SCD1/SCD2:** Nəsimi SCD2-SCD1: 4,611.29, Xətai: -4,060.28, Yasamal: -551.01. Tarixi sahiblik filialı olan SCD2, rəhbər üçün keçmiş hesabat; cari filial rejimi SCD1 idarəetmə görünüşüdür.
- **(f) İndeks:** ən yavaş sorğu kateqoriya filtridir. İndeksdən əvvəl 0.0075 s; dim_item və fact_event indekslərindən sonra 0.0027 s.
- **SQL injection:** Unfiltered SQL `Xətai' OR '1'='1` ilə 3 filial qaytardı; parametrli SQL eyni giriş üçün 0 nəticə qaytardı.
