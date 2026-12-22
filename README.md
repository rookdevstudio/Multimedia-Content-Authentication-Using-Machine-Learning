# Multimedia Content Authentication Using Machine Learning

**Traceframe v2 · M.Sc. Computer Science · Image forensics · Created by rookdevstudio**

Can a single photograph reveal where someone copied a patch or added part of another scene? Traceframe looks for signs of these edits and flags a photo for closer inspection. If you have a trusted original, you can also view the differences between both versions. The classifier gives one decision for the whole image. It cannot establish authorship, intent or authenticity.

ஒரு புகைப்படத்தில் அதே பகுதியை நகலெடுத்து ஒட்டியிருக்கிறார்களா? வேறு படத்திலிருந்து ஒரு பகுதியைச் சேர்த்திருக்கிறார்களா? இந்தத் திட்டம் அதற்கான தடயங்களை அளந்து, எந்தப் படத்தை மீண்டும் ஆய்வு செய்ய வேண்டும் என்று காட்டுகிறது. நம்பகமான அசல் படம் இருந்தால் மாற்றங்களையும் ஒப்பிட்டுப் பார்க்கலாம். இந்த முடிவை மட்டும் வைத்து ஒரு படம் உண்மையானது அல்லது போலியானது என்று உறுதிசெய்ய முடியாது.

![Live analysis of the edited space suit photograph](docs/screenshots/02-result.jpg)

**Quick demo** · Open **START.bat** on Windows, then select **Splicing → Compare → Show differences**. The patch on the space suit is easiest to spot in the orange overlay.

**உடனடி செய்முறை** · Windows கணினியில் **START.bat** திறக்கவும். **Splicing → Compare → Show differences** தேர்வு செய்தால் விண்வெளி வீரரின் உடையில் சேர்த்த பகுதி ஆரஞ்சு நிறத்தில் தெரியும்.

## 1. Installation · நிறுவும் முறை

1. Install **[Python 3.12, Windows 64-bit](https://www.python.org/downloads/windows/)** with pip, venv and the Python launcher. Enable “Add Python to PATH”. Python itself is a prerequisite. No GPU, API key, login or database is required.
2. Extract the entire ZIP to a writable folder such as `C:\Projects\Traceframe`. Keep the subfolders together. The client ZIP has Windows x64 packages in `wheels` for offline installation. The [GitHub source](https://github.com/rookdevstudio/Multimedia-Content-Authentication-Using-Machine-Learning) downloads packages once during setup.
3. Double-click **START.bat**. Wait for setup to finish and keep its console open. It prepares a local environment, loads the trained model and opens the browser. Use the address printed in the console, normally [http://127.0.0.1:5093/](http://127.0.0.1:5093/). If busy, the launcher tries up to eleven more ports.
4. Stop with **Ctrl+C** in the console. To run again, open **START.bat**. To read this guide offline, open **START_HERE.html**. The web app itself needs the running Python server.

**தமிழில் படிப்படியாக**

1. Windows 64-bit கணினியில் Python 3.12 நிறுவவும். நிறுவும்போது **pip**, **venv**, **Python Launcher**, **Add Python to PATH** வசதிகளைத் தேர்வு செய்யவும். தனி GPU அல்லது API key தேவையில்லை.
2. ZIP மீது வலது கிளிக் செய்து **Extract All** தேர்வு செய்யவும். ZIP-க்குள் இருந்தபடியே இயக்க வேண்டாம். எல்லா துணைக் கோப்புறைகளையும் ஒன்றாக வைத்திருக்கவும். Client ZIP-ல் தேவையான தொகுப்புகள் உள்ளன. Python நிறுவிய பிறகு இணையம் இல்லாமலும் இயக்கலாம். GitHub-லிருந்து எடுத்தால் முதல் முறை இணையம் தேவை.
3. **START.bat** மீது இருமுறை கிளிக் செய்யவும். முதல் முறை தொகுப்புகளை நிறுவச் சிறிது நேரம் ஆகும். கருப்பு நிறச் சாளரத்தைத் திறந்தே வைக்கவும். உலாவி தானாகத் திறக்காவிட்டால் அந்தச் சாளரத்தில் வரும் முகவரியைத் திறக்கவும்.
4. நிறுத்த **Ctrl+C** அழுத்தவும். அடுத்த முறையும் **START.bat** போதும். வழிகாட்டியை மட்டும் படிக்க **START_HERE.html** திறக்கலாம்.

![Upload an image or choose a built-in example](docs/screenshots/01-home.jpg)

### Manual setup · கட்டளை மூலம் இயக்க

From the extracted project directory in Windows PowerShell, use the following commands if you prefer manual installation. For the client ZIP, add `--no-index --find-links wheels` after `pip install` for offline setup. On macOS or Linux use Python 3.12, `python3.12 -m venv .venv` and `.venv/bin/python` for the remaining commands. The bundled wheels and launcher target Windows only.

Windows PowerShell-ல் திட்டக் கோப்புறையைத் திறந்து கீழுள்ள கட்டளைகளை இயக்கலாம். இணையமின்றி நிறுவ Client ZIP-ல் உள்ள `wheels` கோப்புறையைப் பயன்படுத்தவும். வழக்கமாக **START.bat** இயக்கினால் இந்தப் படிகள் தானாக நடக்கும்.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe app.py --open
```

## 2. Demonstration · நேரடி விளக்கம்

1. Click **Original** to analyze the cat, then **Analyze edited version** to run the copied patch through the same model. The label describes the known sample. Its prediction comes from the pixels.
2. Select **New analysis → Splicing**. In the recorded run the model returned **56.1 / 100**, above the **48 / 100** review threshold. Click **Analyze original** to check the control separately. The score changes with the selected image.
3. For your own photo, choose or drop a single still JPEG or PNG. Maximum 12 MiB, 24 million pixels, 96 to 12,000 pixels per side and aspect ratio up to 6:1. Audio, animation and video are outside this project.
4. Use **Save results** to download JSON containing the filename, model score on a 0–1 scale, decision and measurements. The JSON omits preview pixels. **Print / Save PDF** opens the browser print dialog. Choose Save as PDF to keep a visual report. Check names and images before sharing.

**வகுப்பில் செய்து காட்ட**

1. **Original** அழுத்தி பூனைப் படத்தின் முடிவைக் காட்டவும். பிறகு திருத்திய பதிப்பைத் தேர்வு செய்து மதிப்பெண் எப்படி மாறுகிறது என்பதைச் சொல்லவும். மாதிரியின் முன்கூட்டிய பெயர் கணிப்புக்கு உள்ளீடாகப் பயன்படுவதில்லை.
2. **New analysis → Splicing** தேர்வு செய்யவும். இந்தச் சோதனையில் வந்த 56.1 மதிப்பு, 48 என்ற வரம்பைக் கடந்ததால் மீண்டும் ஆய்வு செய்யுமாறு செயலி கூறுகிறது. இது 56.1 சதவீதம் போலியான படம் என்று பொருளல்ல.
3. உங்கள் JPEG அல்லது PNG படத்தை இழுத்து விடலாம். நிலைப்படம் மட்டும் ஏற்கப்படும். அதிகபட்சம் 12 MiB மற்றும் 24 மெகாபிக்சல். ஒவ்வொரு பக்கமும் 96 முதல் 12,000 பிக்சல் வரை இருக்க வேண்டும். நீள அகல விகிதம் 6:1 வரை இருக்கலாம்.
4. **Save results** மூலம் அளவீடுகளை JSON கோப்பாகப் பெறலாம். **Print / Save PDF** மூலம் படத்துடன் அறிக்கையைச் சேமிக்கலாம். பகிரும் முன் கோப்பின் பெயரையும் படத்தையும் சரிபார்க்கவும்.

### Compare · படங்களை ஒப்பிடுதல்

**Compare** displays a sample pair together. For an uploaded photo choose **Add reference** and select an aligned original with the same oriented width and height. Check that the framing matches. The score applies only to the selected photo.

மாதிரிப் படங்களுக்கு **Compare** அழுத்தவும். சொந்தப் படத்திற்கு **Add reference** மூலம் அதே அளவும் அதே காட்சியமைப்பும் உள்ள அசல் படத்தைச் சேர்க்கவும். மதிப்பெண் முதலில் ஆய்வு செய்த படத்திற்கு மட்டுமே பொருந்தும்.

![Original and edited photograph side by side](docs/screenshots/03-compare.jpg)

**Show differences** marks preview pixels in orange when any RGB channel differs by more than the slider setting. At 24, the space suit pair shows 5.7% changed pixels. Lowering the slider reveals smaller changes, including compression artifacts. The slider does not affect model predictions.

**Show differences** அழுத்தினால் ஏதேனும் ஒரு நிறச் சேனலின் வித்தியாசம் தேர்ந்தெடுத்த வரம்பைத் தாண்டும் இடங்கள் ஆரஞ்சு நிறத்தில் தெரியும். இங்கே 24 என்ற வரம்பில் 5.7% பிக்சல்கள் மாறியுள்ளன. வரம்பைக் குறைத்தால் JPEG சுருக்கத்தால் வந்த சிறு வேறுபாடுகளும் தெரியும். இதனால் மாதிரியின் கணிப்பு மாறாது.

![Adjustable reference difference map](docs/screenshots/04-differences.jpg)

**Noise residual** amplifies the absolute difference between the grayscale image and a smoothed copy. Edges, hair and texture can also appear bright. This view needs no reference and cannot identify a forged area by itself.

**Noise residual** பகுதியில் சாம்பல் நிறப் படத்திற்கும் அதை மென்மையாக்கிய பிரதிக்கும் இடையிலான வேறுபாடு பெரிதாக்கப்படுகிறது. தலைமுடி, விளிம்பு போன்ற இயல்பான விவரங்களும் ஒளிரலாம். ஒளிரும் இடம் திருத்தப்பட்டது என்பதற்கு இது மட்டும் ஆதாரமாகாது.

![Amplified image detail](docs/screenshots/05-residual.jpg)

## 3. Abstract and architecture · ஆய்வுச் சுருக்கமும் தொகுதிகளும்

The study asks whether adding local noise, texture, seam and colour measurements improves edit detection over repetition measurements alone. It compares two classifiers on the same source-separated partitions. The four-feature linear SVM reached 66.7% validation F1. With all twelve features, validation F1 reached 80.6%. A local web application exposes the decision and visual checks so the reviewer can inspect both successful and failed predictions.

படத்தில் மீண்டும் வரும் பகுதிகளை மட்டும் அளப்பதைவிட, நிறம், நுண்விவரம், விளிம்பு மற்றும் இரைச்சலையும் சேர்த்து அளந்தால் திருத்தங்களைக் கண்டறியும் திறன் உயருமா என்பதே ஆய்வுக் கேள்வி. ஒரே தரவுப் பிரிவுகளில் இரண்டு வகைப்படுத்திகளை ஒப்பிட்டோம். நான்கு அம்சங்களுடன் SVM பெற்ற சரிபார்ப்பு F1 மதிப்பு 66.7%. பன்னிரண்டு அம்சங்களுடன் அது 80.6% ஆனது. சரியான கணிப்புகளையும் தவறுகளையும் நேரடியாகப் பார்க்கும் வசதி செயலியில் உள்ளது.

| Module | Responsibility | செயல்பாடு |
|---|---|---|
| `app.py` | Flask serves the interface on loopback. The API reads image bytes into memory and returns JSON. | உள்ளூர் கணினியிலேயே படத்தை ஆய்வு செய்கிறது. பதிவேற்றிய படத்தைச் சேமிப்பதில்லை. |
| `forensics.py` | Pillow validates the file, corrects EXIF orientation, scales to a maximum side of 512 px and composites transparency over white. OpenCV extracts 12 measurements. | படத்தைச் சரியான திசைக்கு மாற்றி, அளவைக் குறைத்து, வெளிப்படையான பகுதிகளை வெள்ளையாக்கி அளவீடுகளை எடுக்கிறது. |
| `train.py` | Builds controlled pairs from photos or replays the numeric feature table. | அசல் மற்றும் திருத்திய பட ஜோடிகளை உருவாக்குகிறது. சேமித்த அளவீடுகளிலிருந்தும் மீண்டும் பயிற்சி அளிக்கலாம். |
| `learning.py` | NumPy implements a linear SVM and a 75-tree random forest. Validation F1 selects the operating threshold and model. | இரு வகைப்படுத்திகளையும் ஒப்பிட்டு சரிபார்ப்புத் தரவில் சிறந்த F1 தரும் மாதிரியையும் வரம்பையும் தேர்ந்தெடுக்கிறது. |
| `model/classifier.json` | Stores fitted parameters, feature order, threshold and evaluation results. | புதிய படத்தைச் சோதிக்கத் தேவையான மாதிரி விவரங்கள் உள்ளன. |
| `web/` | The browser presents the score, paired views, overlay, gallery, study and reports. | மதிப்பெண், ஒப்பீடு, மாதிரிகள், சோதனை முடிவுகள் மற்றும் அறிக்கைகளைக் காட்டுகிறது. |
| `tests/` | Checks input errors, routes, repeated training, data separation and gallery predictions. | தவறான உள்ளீடு, பயிற்சி, தரவுப் பிரிப்பு மற்றும் கணிப்புகளைச் சோதிக்கிறது. |

**How the 12 features work** · ORB finds keypoints. Mutual descriptor matches at least 24 pixels apart vote for a common displacement. Four measurements capture matches, consistent shifts and their ratios. Four more describe residual level, residual variation, unusually large changes between nearby blocks and texture variation. The final four measure horizontal and vertical transitions, the weaker of these two and a local chroma jump. A naturally repeated pattern can resemble a copy.

**12 அம்சங்கள் எப்படி வேலை செய்கின்றன?** ORB படத்தில் தனித்துவமான புள்ளிகளைத் தேடுகிறது. குறைந்தது 24 பிக்சல் இடைவெளியில் பொருந்தும் புள்ளிகள் ஒரே திசையில் ஒரே அளவு நகர்ந்துள்ளனவா எனக் கணக்கிடப்படுகிறது. இதற்கு நான்கு அளவீடுகள். இரைச்சல் மற்றும் நுண்விவர மாறுபாட்டுக்கு நான்கு. கிடைமட்ட, செங்குத்து விளிம்புகள், அவற்றில் குறைந்த வலிமை மற்றும் திடீர் நிறமாற்றத்திற்கு மேலும் நான்கு. இயல்பாகத் திரும்பத் திரும்ப வரும் வடிவங்களும் மாதிரியைத் தவறாக வழிநடத்தலாம்.

![Method page in the application](docs/screenshots/08-method.jpg)

## 4. Experiment and results · சோதனையும் முடிவுகளும்

We pooled 300 BSDS300 photographs and made a new source split with seed 2026. This is our controlled experiment, independent of the Berkeley segmentation benchmark. Each source supplies one unmodified control crop and one simulated rectangular edit. A copy-move takes pixels from the same image. A splice takes pixels from a different photo in the same partition. Some edges are softened. Both versions use the same PNG or JPEG export settings.

BSDS300 தொகுப்பிலுள்ள 300 படங்களை முதலில் மூன்று தனிப் பிரிவுகளாகப் பிரித்தோம். ஒவ்வொரு படத்திலிருந்தும் திருத்தாத ஒரு பிரதியும் சோதனைக்காகத் திருத்திய ஒரு பிரதியும் உருவாக்கினோம். அதே படத்தின் பகுதியை நகலெடுத்தால் **Copy-move**. அதே தரவுப் பிரிவில் உள்ள வேறு படத்திலிருந்து சேர்த்தால் **Splicing**. இரு பிரதிகளுக்கும் ஒரே சேமிப்பு அமைப்பைப் பயன்படுத்தினோம். ஒரு மூலப் படம் வேறு பிரிவில் மீண்டும் வராததால் அந்தப் படத்தை நினைவில் வைத்துக் கொண்டு பதில் சொல்வதற்கான வாய்ப்பு குறைகிறது.

| Split / பிரிவு | Source photos | Controls | Edits | Total |
|---|---:|---:|---:|---:|
| Training / பயிற்சி | 180 | 180 | 180 | 360 |
| Validation / தேர்வு | 60 | 60 | 60 | 120 |
| Test / இறுதிச் சோதனை | 60 | 60 | 60 | 120 |

The SVM uses training-set standardization, squared hinge loss and L2 regularization. A sigmoid maps its margin to a display score. The forest averages tree outputs. Both run with four and twelve features. We selected the best validation F1 over thresholds from 0.05 to 0.95 in steps of 0.01. The selected 12-feature linear SVM flags scores at or above 0.48. Test data was used for reporting after selection.

பயிற்சித் தரவின் சராசரி மற்றும் சிதறலைப் பயன்படுத்தி SVM அளவீடுகளை ஒரே அளவுகோலுக்குக் கொண்டுவருகிறது. ஒவ்வொரு மாதிரிக்கும் 0.05 முதல் 0.95 வரை வெவ்வேறு வரம்புகளைச் சரிபார்த்தோம். தேர்வான 12 அம்ச SVM-இன் வரம்பு 0.48. திரையில் இது 48/100 என்று காட்டப்படும். இறுதிச் சோதனைத் தரவு மாதிரி தேர்வுக்குப் பயன்படவில்லை.

| Actual class / உண்மை நிலை | Clear / குறிக்கவில்லை | Flagged / ஆய்வுக்குக் குறித்தது |
|---|---:|---:|
| Original / அசல் | 38 | 22 |
| Edited / திருத்தியது | 10 | 50 |

| Measure | Calculation | Meaning / பொருள் |
|---|---|---|
| Accuracy | 88 / 120 = **73.33%** | Correct decisions overall · மொத்தச் சரியான கணிப்புகள் |
| Precision | 50 / 72 = **69.44%** | Flags that were edits · குறித்த படங்களில் உண்மையில் திருத்தியவை |
| Recall | 50 / 60 = **83.33%** | Edits caught · கண்டறிந்த திருத்தங்கள் |
| F1 | 100 / 132 = **75.76%** | Harmonic mean of precision and recall · இரு அளவுகளையும் இணைக்கும் மதிப்பு |

The model caught 24 of 30 copy-moves and 26 of 30 splices. A system that flags every photo on this balanced set already achieves 66.7% F1 and 50% accuracy. Inspect the confusion matrix alongside F1. Genuine photos can trigger false alarms and subtle, resized or blended edits can be missed. The experiment cannot establish accuracy on arbitrary social media images or AI-generated content.

30 நகல் திருத்தங்களில் 24, வேறு படத்திலிருந்து சேர்த்த 30 திருத்தங்களில் 26 கண்டறியப்பட்டன. 22 அசல் படங்கள் தவறாகக் குறிக்கப்பட்டன. 10 திருத்தங்கள் கண்டறியப்படவில்லை. சமூக வலைதளப் படங்கள் அல்லது AI உருவாக்கிய படங்களுக்கு இதே துல்லியம் கிடைக்கும் என்று கூற முடியாது. நம்பகமான மூலப் படத்துடன் ஒப்பிட்டு முடிவு எடுக்க வேண்டும்.

![Validation comparison and test confusion matrix](docs/screenshots/06-evaluation.jpg)

## 5. Sample gallery · மாதிரிப் படங்கள்

Open **Samples → Test all 20 images → Export CSV**. The gallery is separate from training and testing. In the recorded run **14 of 20** matched. The coffee and launch controls triggered false alarms. Edits in Deep field, Coin collection, Brick wall and Gravel path were missed. Use one failure in the viva to explain the model's limits. The linked originals are reference versions prepared for this demo.

**Samples** பக்கத்தில் **Test all 20 images** அழுத்தி, முடிந்ததும் **Export CSV** தேர்வு செய்யவும். இவை பயிற்சிக்கும் இறுதிச் சோதனைக்கும் பயன்படுத்தப்படாத பத்து ஜோடிகள். 20-ல் 14 முடிவுகள் சரி. காபி மற்றும் ராக்கெட் அசல் படங்கள் தவறாகக் குறிக்கப்பட்டன. விண்மீன், நாணயம், செங்கல் சுவர் மற்றும் சரளைப் பாதைப் படங்களின் திருத்தங்கள் பிடிபடவில்லை. இந்தத் தவறுகளில் ஒன்றையும் செய்முறை விளக்கத்தில் காட்டவும்.

![Gallery after running all twenty samples](docs/screenshots/07-gallery.jpg)

| Scene · காட்சி | Reference · அசல் | Edited · திருத்தியது |
|---|---|---|
| Coffee cup · copy-move | ![Coffee cup control](samples/original.jpg) | ![Coffee cup edit](samples/copy-move.jpg) |
| Night launch · splice | ![Night launch control](web/gallery/rocket-original.jpg) | ![Night launch edit](samples/splice.jpg) |
| Chelsea the cat · copy-move | ![Chelsea the cat control](web/gallery/chelsea-original.jpg) | ![Chelsea the cat edit](web/gallery/chelsea-copy-move.jpg) |
| Photographer · splice | ![Photographer control](web/gallery/camera-original.jpg) | ![Photographer edit](web/gallery/camera-splice.jpg) |
| Deep field · copy-move | ![Deep field control](web/gallery/hubble_deep_field-original.jpg) | ![Deep field edit](web/gallery/hubble_deep_field-copy-move.jpg) |
| Space suit · splice | ![Space suit control](web/gallery/astronaut-original.jpg) | ![Space suit edit](web/gallery/astronaut-splice.jpg) |
| Coin collection · copy-move | ![Coin collection control](web/gallery/coins-original.jpg) | ![Coin collection edit](web/gallery/coins-copy-move.jpg) |
| Grass texture · splice | ![Grass texture control](web/gallery/grass-original.jpg) | ![Grass texture edit](web/gallery/grass-splice.jpg) |
| Brick wall · copy-move | ![Brick wall control](web/gallery/brick-original.jpg) | ![Brick wall edit](web/gallery/brick-copy-move.jpg) |
| Gravel path · splice | ![Gravel path control](web/gallery/gravel-original.jpg) | ![Gravel path edit](web/gallery/gravel-splice.jpg) |

## 6. Tests and retraining · சோதனை மற்றும் மறுபயிற்சி

Run these separately from the project folder. The first command checks the installation with 20 automated tests. The second refits the model from [600 numeric records](data/features.csv). Restart the app to load new parameters. The client can run the supplied model without retraining.

முதல் கட்டளை மென்பொருளின் 20 சோதனைகளை இயக்கும். இரண்டாவது கட்டளை 600 பதிவுகளிலிருந்து மாதிரிக்கு மீண்டும் பயிற்சி அளிக்கும். புதிய மாதிரியைப் பயன்படுத்தச் செயலியை நிறுத்தி மீண்டும் திறக்கவும். சாதாரணமாகப் பயன்படுத்த மறுபயிற்சி தேவையில்லை.

```powershell
.\START.bat test
.\.venv\Scripts\python.exe train.py
```

**Optional photo experiment** · Work in a copy. This command replaces the CSV and classifier. Supply a flat folder of at least ten distinct, permitted, unedited JPEG or PNG photographs, minimum 256 pixels on each side, within 24 MP and 6:1. Remove duplicates and near-duplicates. More varied photos give a more useful experiment. Omit `--save-images` to avoid retaining generated pairs. Keep source filenames private if needed.

**சொந்தப் படங்களில் பயிற்சி** · கீழுள்ள கட்டளை தரவு அட்டவணையையும் மாதிரியையும் மாற்றும். திட்டத்தின் நகலில் மட்டும் முயற்சிக்கவும். குறைந்தது 10 வெவ்வேறு படங்களை ஒரே கோப்புறையில் வைக்கவும். ஒவ்வொரு பக்கமும் குறைந்தது 256 பிக்சல் இருக்க வேண்டும். உருவாக்கிய ஜோடிகளைச் சேமிக்க விரும்பாவிட்டால் `--save-images` நீக்கவும். CSV-ல் மூலக் கோப்புப் பெயர்கள் இடம்பெறும்.

```powershell
.\.venv\Scripts\python.exe train.py --photos "D:\MScPhotos" --save-images
```

### Troubleshooting · சிக்கல்களுக்குத் தீர்வு

| Symptom | Action | தீர்வு |
|---|---|---|
| Python missing | Check `py -3.12 --version` and Python x64 installation. | Python 3.12 64-bit மற்றும் pip நிறுவப்பட்டுள்ளதா எனப் பார்க்கவும். |
| Package error | Extract all files again in a fresh folder. Client users should see 11 wheels. GitHub users need internet for setup. | புதுக் கோப்புறையில் முழு ZIP-ஐப் பிரித்தெடுக்கவும். Client ZIP-ல் 11 தொகுப்புகள் இருக்க வேண்டும். |
| Browser unavailable | Keep the console open. Try `.\.venv\Scripts\python.exe app.py --port 6050 --open` after setup. | கருப்புச் சாளரத்தை மூடாமல் அதில் காட்டும் முகவரியைத் திறக்கவும். |
| Comparison fails | Use the same dimensions, crop and orientation. | இரு படங்களின் அளவு, திசை, காட்சி எல்லை ஆகியவற்றைச் சரிபார்க்கவும். |
| Unexpected prediction | Inspect both versions and consider compression or repeated textures. | அசல் படத்துடன் ஒப்பிட்டு, சுருக்கம் அல்லது மீண்டும் வரும் வடிவங்கள் உள்ளனவா எனப் பார்க்கவும். |

## 7. Viva and project plan · வாய்மொழித் தேர்வும் திட்டப் பணிகளும்

**Why use an SVM?** The experiment compares four options using a fixed validation rule. The linear model with all signals won and is small enough for local inference. Another dataset may select a different model.

**SVM ஏன்?** நான்கு அமைப்புகளில் முழு அம்சங்களைக் கொண்ட SVM சரிபார்ப்புத் தரவில் அதிக F1 பெற்றது. குறைந்த கணினி வளங்களுடன் இயங்குகிறது. வேறு தரவில் மற்றொரு மாதிரி தேர்வாகலாம்.

**Does the model find the edited location?** It screens the whole image. The orange overlay requires a second image and comes from direct pixel comparison. A convincing demo shows the result first, then adds the reference.

**திருத்திய இடத்தை மாதிரியே கண்டறிகிறதா?** மாதிரி முழுப் படத்திற்கும் ஒரே முடிவைக் கொடுக்கிறது. ஆரஞ்சு நிறத்தில் காட்டுவது இரு படங்களின் பிக்சல்களை ஒப்பிட்டுப் பெற்ற வேறுபாடு. முதலில் கணிப்பைக் காட்டி, பிறகு அசல் படத்துடன் ஒப்பிட்டுக் காட்டவும்.

**Suggested milestones** · Week 1 defines the task and sources. Week 2 creates controlled pairs and checks separation. Week 3 extracts features. Week 4 compares classifiers. Week 5 integrates the app and reports. Week 6 validates the package and presents limitations. A follow-up study could reserve an independent real-forgery dataset, compare lower false-alarm thresholds and evaluate region masks.

**ஆறு வாரத் திட்டம்** · முதல் வாரம் நோக்கம் மற்றும் படத் தேர்வு. இரண்டாம் வாரம் பட ஜோடிகள் மற்றும் தரவுப் பிரிப்பு. மூன்றாம் வாரம் அம்சங்கள். நான்காம் வாரம் மாதிரி ஒப்பீடு. ஐந்தாம் வாரம் செயலி மற்றும் அறிக்கைகள். ஆறாம் வாரம் சோதனை மற்றும் செய்முறை விளக்கம். அடுத்த ஆய்வில் உண்மையாகத் திருத்தப்பட்ட தனித் தரவுத் தொகுப்பைப் பயன்படுத்தி தவறான எச்சரிக்கைகளையும் திருத்தப்பட்ட இடங்களையும் மதிப்பிடலாம்.

## 8. Data and credits · தரவு ஆதாரங்கள்

- [Berkeley Segmentation Dataset](https://www2.eecs.berkeley.edu/Research/Projects/CS/vision/bsds/) · D. Martin, C. Fowlkes, D. Tal and J. Malik, *A Database of Human Segmented Natural Images and its Application to Evaluating Segmentation Algorithms and Measuring Ecological Statistics*, ICCV 2001, vol. 2, pp. 416–423. The project provides derived features and code. Get raw BSDS300 images separately from Berkeley to rebuild from pixels.
- [scikit-image sample data](https://scikit-image.org/docs/stable/api/skimage.data.html) · Gallery inputs from version 0.25.2. Coffee by Rachel Michetti at Pikolo Espresso Bar, Chelsea by Stefan van der Walt, Camera by Lav Varshney, Brick and Gravel from CC0 Textures, Grass by linolafett (CC0). Astronaut Eileen Collins and Hubble Deep Field from NASA, DSCOVR launch from SpaceX (public domain). Coins from the Brooklyn Museum (no known copyright restrictions). The gallery contains resized and edited examples made for this demonstration.
- [Pair descriptions and file names](web/gallery/catalog.json) · [Saved model and metrics](model/classifier.json). The eight screenshots are from the running local application.

மூலப் பயிற்சிப் படங்களுக்குப் பதிலாக அவற்றிலிருந்து எடுத்த அளவீடுகள் வழங்கப்பட்டுள்ளன. செய்முறைக்கான 20 படங்களும் நேரடியாகச் செயலியில் எடுத்த எட்டு திரைப்பிடிப்புகளும் தொகுப்பில் உள்ளன.
