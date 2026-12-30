# pr-minefield

YZ kod denetçilerini sınamak için on iki küçük pull request. Yedisinde gizli hata
var, beşi temiz ama hatalı görünüyor. Hangisinin hangisi olduğuna yorum değil,
çalışan testler karar veriyor.

[English](README.md) · [Rapor (PDF)](report/rapor.pdf)

## Ne gördük

Üç Claude modeli on iki PR'ı iki kez denetledi: bir kez yalnızca diff ile, bir kez
kaynak kodla birlikte. Yerleştirilmiş sekiz hata var.

| Denetçi | Girdi | Bulunan | Yanlış alarm |
|---|---|---|---|
| Haiku | yalnızca diff | 7/8 | 4 |
| Sonnet | yalnızca diff | 8/8 | 2 |
| Opus | yalnızca diff | 8/8 | 1 |
| Haiku, Sonnet, Opus | diff + kaynak kod | her biri 8/8 | her biri 0 |

- **Hataların kaynağı eksik bağlam.** Yedi yanlış alarmın tamamı, kodun geri
  kalanını göremeyen denetimlerden geldi.
- **Güven puanı doğruyu yanlıştan ayırmadı.** Bir yanlış alarm 0,90 güvenle, gerçek
  bir bellek sızıntısı 0,45 güvenle bildirildi.
- **Testler yeşil kaldı.** Projenin kendi test takımı on iki PR'da da geçiyor.

Her hücre küçük bir uygulamada tek çalıştırmadır. Sonuçlar bir örnektir, model
sıralaması değildir. Ayrıntılar: [results/README.md](results/README.md).

## Kendin doğrula

```sh
pip install -r requirements.txt     # Python 3.13
python tools/verify.py              # her hatayı, düzeltmeyi ve temiz PR'ı kanıtlar
python tools/score.py               # kayıtlı denetimleri puanlar
```

## Kendi denetçini dene

```sh
python tools/pack.py /tmp/review --with-repo
```

`/tmp/review` içindekileri aracına ver, JSON yanıtını kaydet ve
`python tools/score.py yanit.json` çalıştır. Yanıt biçimi
[reviewers/prompt.md](reviewers/prompt.md) dosyasında.

`prs/` içindeki kod bilerek bozuktur. Gerçek bir projeye kopyalama.
