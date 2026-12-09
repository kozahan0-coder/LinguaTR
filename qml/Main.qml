import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import QtQuick.Dialogs

ApplicationWindow {
    id: win
    visible: true
    width: 1150; height: 780
    minimumWidth: 760; minimumHeight: 560
    title: "LinguaTR · " + vm.versionLabel
    color: "#f5f7fa"
    property var vm: backend.ui
    property color ink: "#172b3b"
    property color muted: "#597080"
    property color accent: "#176b63"
    Connections {
        target: backend
        function onChanged() {
            const old = win.vm
            win.vm = backend.ui
            const pageChanged = old.view !== vm.view || old.itemId !== vm.itemId || old.category !== vm.category
            if (pageChanged && scroll.contentItem) scroll.contentItem.contentY = 0
            if (old.category !== vm.category) search.text = vm.query
            if (pageChanged && (vm.view === "detail" || vm.view === "lesson_production")) {
                draft.text = vm.savedDraft
                lessonChecked.checked = false
            }
            if (old.view !== vm.view && vm.view === "exam_production") {
                writing.clear(); spoken.clear(); ws.clear(); ss.clear()
                reviewer.checked = false; confirmTranscript.checked = false
            }
        }
    }
    FolderDialog { id: audioFolder; title: "Çevrimdışı audio klasörünü seç"; onAccepted: backend.selectAudioRoot(selectedFolder.toString()) }
    FileDialog { id: engineArchive; title: "Güvenilir motor ZIP arşivi"; nameFilters: ["ZIP (*.zip)"]; onAccepted: archivePath.text=selectedFile.toString() }
    FileDialog { id: importer; title: "RC7 öğrenci yedeğini seç"; nameFilters: ["Öğrenci yedeği (*.json *.sqlite3 *.sqlite *.db)", "Tüm dosyalar (*)"]; onAccepted: backend.importLegacy(selectedFile.toString()) }
    FileDialog { id: restorer; title: "LinguaTR 9 SQLite yedeğini seç"; nameFilters: ["SQLite (*.sqlite3 *.sqlite *.db)"]; onAccepted: restoreConfirm.open() }
    Dialog { id: restoreConfirm; width: Math.min(460, win.width - 48); title: "Öğrenci kayıtları değiştirilecek"; modal: true; standardButtons: Dialog.Ok | Dialog.Cancel
        anchors.centerIn: parent
        contentItem: Label { width: 420; wrapMode: Text.WordWrap; text: "Seçilen yedek mevcut kayıtların yerine geçer; birleştirme yapılmaz. Önce mevcut veritabanının otomatik yedeği alınır. Devam edilsin mi?" }
        onAccepted: backend.restoreNative(restorer.selectedFile.toString())
    }
    FileDialog { id: saver; title: "Yeni SQLite yedeği"; fileMode: FileDialog.SaveFile; nameFilters: ["SQLite (*.sqlite3)"]; onAccepted: backend.backup(selectedFile.toString()) }
    component H1: Label { font.pixelSize: 29; font.bold: true; color: win.ink; wrapMode: Text.WordWrap; Layout.fillWidth: true }
    component Body: Label { font.pixelSize: 16; color: win.ink; wrapMode: Text.WordWrap; textFormat: Text.PlainText; Layout.fillWidth: true }
    component Muted: Body { color: win.muted; font.pixelSize: 14 }
    component Action: Button { font.pixelSize: 16; padding: 12; Layout.fillWidth: true }
    RowLayout {
        anchors.fill: parent; spacing: 0
        Rectangle {
            Layout.fillHeight: true; Layout.preferredWidth: 190; color: "#173b42"
            ColumnLayout {
                anchors.fill: parent; anchors.margins: 16; spacing: 10
                Label { text: "LinguaTR"; color: "white"; font.pixelSize: 24; font.bold: true }
                Label { text: "MASAÜSTÜ · BETA"; color: "#acd5cf"; font.pixelSize: 11 }
                Item { Layout.preferredHeight: 18 }
                Repeater {
                    model: [{label:"Bugün",page:"today"},{label:"Kurs",cat:"lesson"},{label:"Pratik",page:"practice"},{label:"Konuşma",cat:"speaking"},{label:"Profil",page:"profile"}]
                    delegate: Button { required property var modelData; text: modelData.label; Layout.fillWidth: true; font.pixelSize: 17; padding: 12; onClicked: modelData.cat ? backend.browse(modelData.cat) : backend.navigate(modelData.page) }
                }
                Item { Layout.fillHeight: true }
                Label { text: "Çevrimdışı çekirdek"; color: "#acd5cf"; font.pixelSize: 12 }
                Label { text: "9.0"; color: "#acd5cf"; font.pixelSize: 12 }
            }
        }
        ColumnLayout {
            Layout.fillWidth: true; Layout.fillHeight: true; spacing: 0
            Rectangle {
                Layout.fillWidth: true; Layout.preferredHeight: 66; color: "white"
                RowLayout { anchors.fill: parent; anchors.margins: 14
                    Label { text: "Öğrenme alanı"; color: win.ink; font.pixelSize: 18; font.bold: true }
                    Item { Layout.fillWidth: true }
                    Label { text: "Çalışma seviyesi"; color: win.muted }
                    ComboBox { model: vm.levels; currentIndex: vm.levels.indexOf(vm.level); enabled: ["today","profile","practice","list"].indexOf(vm.view)>=0; onActivated: backend.setLevel(currentText) }
                }
            }
            Rectangle { Layout.fillWidth: true; Layout.preferredHeight: 1; color: "#dce5e8" }
            ScrollView {
                id: scroll; Layout.fillWidth: true; Layout.fillHeight: true; clip: true
                contentWidth: availableWidth
                ColumnLayout {
                    width: scroll.availableWidth - 48; x: 24; spacing: 13
                    Item { Layout.preferredHeight: 10 }
                    H1 { text: vm.view === "today" ? "Bugünkü çalışma" : vm.view === "practice" ? "Beceri merkezi" : vm.view === "profile" ? "Profil ve veriler" : vm.view === "list" ? vm.categoryTitle : vm.view === "exam_result" ? "Değerlendirme sonucu" : vm.view === "models" ? "Yerel model merkezi" : vm.view === "memory" ? "Hata defteri" : vm.view === "tutor" ? "Yerel AI öğretmen" : vm.view === "placement" ? "Başlangıç taraması" : vm.view === "placement_result" ? "Önerilen çalışma seviyesi" : vm.view === "roleplay" ? "Rol yapma · " + vm.title : vm.view === "lesson_production" ? "Üretim · " + vm.title : vm.view === "exam_production" ? "Yazma ve konuşma" : vm.title }
                    Muted { visible: vm.view === "today"; text: "Seviye " + vm.level + " · Sıradaki tamamlanmamış konuya geç." }
                    Rectangle {
                        visible: vm.view === "today" && vm.onboarded; Layout.fillWidth: true; Layout.preferredHeight: 165; color: "#dcefe9"; radius: 12
                        ColumnLayout { anchors.fill: parent; anchors.margins: 18
                            Label { text: "Öğrenmeye devam et"; font.pixelSize: 24; font.bold: true; color: win.ink }
                            Body { text: vm.level + " · " + vm.lessonProgress.passed + " / " + vm.lessonProgress.total + " ders tamamlandı" }
                            Button { text: vm.lessonProgress.passed === vm.lessonProgress.total ? "Seviye sonu değerlendirmesine geç" : "Sıradaki ders →"; font.pixelSize: 17; onClicked: backend.nextLesson() }
                        }
                    }
                    Rectangle {
                        visible: vm.view === "today" && !vm.onboarded; Layout.fillWidth: true; implicitHeight: welcome.implicitHeight + 36; radius: 12; color: "#dcefe9"
                        ColumnLayout { id: welcome; anchors.fill: parent; anchors.margins: 18
                            H1 { text: "İngilizce öğrenmeye başlayalım"; font.pixelSize: 24 }
                            Body { text: "İlk adımını seç. Temel kurs için AI modeli gerekmez." }
                            Action { text: "Hiç İngilizce bilmiyorum · A0"; onClicked: { backend.setLevel("A0"); backend.nextLesson() } }
                            Action { text: "Başlangıç seviyemi bul"; onClicked: backend.startPlacement() }
                            Action { text: "Seviyemi biliyorum · seçili " + vm.level; onClicked: { backend.setLevel(vm.level); backend.nextLesson() } }
                        }
                    }
                    Body { visible: vm.view === "today"; text: "Tekrar zamanı gelen kelimeler: " + vm.due }
                    Action { visible: vm.view === "practice" || vm.view === "today"; text: "Yerel AI öğretmen (isteğe bağlı)"; onClicked: backend.navigate("tutor") }
                    RowLayout { visible: vm.view === "tutor" || vm.view === "profile"; Layout.fillWidth: true
                        Action { text: "Model merkezi"; onClicked: backend.navigate("models") }
                        Action { text: "Hata defteri"; onClicked: backend.navigate("memory") }
                    }
                    ColumnLayout { visible: vm.view === "models"; Layout.fillWidth: true
                        Body { text: "Kullanacağın modeli seç. İndirme bitince doğrulanan dosya otomatik etkinleşir. Sonraki çalışmalar çevrimdışı yapılır." }
                        Repeater {
                            model: [{kind:"ai", label:"Yerel öğretmen", file:vm.aiModel},
                                    {kind:"whisper", label:"Whisper · konuşmayı yazıya çevirme", file:vm.whisperModel},
                                    {kind:"piper", label:"Piper · İngilizce seslendirme", file:vm.piperModel}]
                            delegate: Body { required property var modelData; text: modelData.label + " · " + (vm.bundledEngines[modelData.kind] ? "motor dahil" : "harici motor") + " · " + (modelData.file ? modelData.file.split(/[\\/]/).pop() : "model seçilmedi") }
                        }
                        GridLayout { columns: 2; Layout.fillWidth: true
                            Button { text: "Öğretmen 1.5B · 1,12 GB"; enabled: !vm.downloadBusy; onClicked: backend.downloadModel("1.5") }
                            Button { text: "Öğretmen 3B · 2,10 GB"; enabled: !vm.downloadBusy; onClicked: backend.downloadModel("3") }
                            Button { text: "Whisper tiny.en · 78 MB"; enabled: !vm.downloadBusy; onClicked: backend.downloadModel("whisper") }
                            Button { text: "Piper Lessac · 63 MB"; enabled: !vm.downloadBusy; onClicked: backend.downloadModel("piper") }
                        }
                        Body { text: vm.downloadProgress; visible: text.length > 0 }
                        Button { text: "İndirmeyi iptal et"; visible: vm.downloadBusy; onClicked: backend.cancelDownload() }
                        Button { text: "Sesi dene"; enabled: vm.piperModel.length>0 && !vm.speechBusy; onClicked: backend.speakText("Welcome to your English lesson.",false) }
                        CheckBox { id: advanced; text: "Gelişmiş motor ve performans ayarları" }
                        ColumnLayout { visible: advanced.checked; Layout.fillWidth: true
                        ComboBox { id: engineKind; model: ["llama", "whisper", "piper"] }
                        RowLayout { Layout.fillWidth: true
                            TextField { id: archivePath; Layout.fillWidth: true; readOnly: true; placeholderText: "Motor ZIP dosyası" }
                            Button { text: "Dosya seç"; enabled: !vm.downloadBusy; onClicked: engineArchive.open() }
                        }
                        TextField { id: archiveHash; Layout.fillWidth: true; placeholderText: "Güvenilir kaynaktan SHA-256 (64 karakter)"; maximumLength: 64 }
                        Action { text: "Motoru arşivden kur"; enabled: !vm.downloadBusy && !vm.aiBusy && !vm.speechBusy && archivePath.text.length>0 && archiveHash.text.length===64; onClicked: backend.installEngineArchive(engineKind.currentText,archivePath.text,archiveHash.text) }
                        Muted { text: "SHA-256 yalnızca dosya bütünlüğünü kanıtlar. Kaynağın güvenilirliğini kontrol et; motor kurulum sırasında çalıştırılmaz." }
                        Body { text: "Donanım · " + vm.hardware.platform + " · " + vm.hardware.threads + " mantıksal işlemci · " + (vm.hardware.ram/1073741824).toFixed(1) + " GiB RAM · " + (vm.hardware.disk/1073741824).toFixed(1) + " GiB boş disk" }
                        Repeater { model: vm.view === "models" ? vm.hardware.gpus : []; delegate: Body { required property var modelData; text: modelData.vendor + " · " + modelData.device + " · " + (modelData.vram/1073741824).toFixed(1) + " GiB VRAM (0 = bilinmiyor)" } }
                        Body { text: "Önerilen model: Qwen " + vm.hardware.recommendedModel + "B. GPU katmanı 0 = CPU. Vulkan yükleyici: " + (vm.hardware.vulkanLoader ? "var" : "yok") + ". Bu, GPU uyumluluğunun kanıtı değildir." }
                        Muted { visible: vm.aiMetrics && vm.aiMetrics.seconds !== undefined; text: visible ? ("Son istek: " + vm.aiMetrics.seconds + " sn · ilk çıktı " + (vm.aiMetrics.firstOutput < 0 ? "yok" : vm.aiMetrics.firstOutput + " sn") + " · istenen/son GPU katmanı " + vm.aiMetrics.requestedLayers + "/" + vm.aiMetrics.usedLayers + (vm.aiMetrics.fallback ? " · CPU tekrar" : "") + (vm.aiMetrics.ok ? "" : " · başarısız")) : "" }
                        RowLayout { Layout.fillWidth: true
                            Label { text: "İş parçacığı" } SpinBox { id: threads; from: 1; to: 128; value: vm.aiThreads }
                            Label { text: "Bağlam" } ComboBox { id: ctx; model: [2048,4096,8192]; currentIndex: [2048,4096,8192].indexOf(vm.aiContext) }
                            Label { text: "GPU katmanı" } SpinBox { id: gpu; from: 0; to: 99; value: vm.aiGpuLayers }
                        }
                        Action { text: "Performans ayarlarını kaydet"; enabled: !vm.aiBusy; onClicked: backend.saveRuntime(threads.value,Number(ctx.currentText),gpu.value) }
                        Action { text: "AMD Vulkan profilini uygula"; visible: vm.hardware.gpus.some(g => g.vendor === "AMD"); enabled: !vm.aiBusy; onClicked: backend.applyAmdProfile() }
                        Action { text: "Donanımı yeniden tara"; onClicked: backend.refreshHardware() }
                        TextField { id: modelRoot; Layout.fillWidth: true; placeholderText: "Model klasörü (ör. /home/.../models)" }
                        Action { text: "Klasörü tara"; onClicked: backend.scanModels(modelRoot.text) }
                        Repeater { model: vm.view === "models" ? vm.models : []
                            delegate: Action { required property var modelData; text: modelData.kind + " · " + modelData.name; onClicked: { if (modelData.kind === "llama") lmModel.text=modelData.path; else if (modelData.kind === "whisper") whModel.text=modelData.path; else if (modelData.kind === "piper") piModel.text=modelData.path } }
                        }
                        Body { text: "llama.cpp · GGUF" }
                        TextField { id: lmExe; Layout.fillWidth: true; text: vm.aiExe; placeholderText: "llama-cli yolu (PATH'te ise boş)" }
                        TextField { id: lmModel; Layout.fillWidth: true; text: vm.aiModel; placeholderText: "GGUF dosyası" }
                        Action { text: "Dil modelini kaydet"; onClicked: backend.configureModel("llama",lmExe.text,lmModel.text) }
                        Body { text: "Whisper.cpp · ggml .bin" }
                        TextField { id: whExe; Layout.fillWidth: true; text: vm.whisperExe; placeholderText: "whisper-cli yolu (PATH'te ise boş)" }
                        TextField { id: whModel; Layout.fillWidth: true; text: vm.whisperModel; placeholderText: "ggml-base.en.bin gibi model" }
                        Action { text: "Whisper ayarını kaydet"; onClicked: backend.configureModel("whisper",whExe.text,whModel.text) }
                        Body { text: "Piper · ONNX ve yanındaki .onnx.json" }
                        TextField { id: piExe; Layout.fillWidth: true; text: vm.piperExe; placeholderText: "piper yolu (PATH'te ise boş)" }
                        TextField { id: piModel; Layout.fillWidth: true; text: vm.piperModel; placeholderText: "Ses modeli .onnx" }
                        Action { text: "Piper ayarını kaydet"; onClicked: backend.configureModel("piper",piExe.text,piModel.text) }
                        RowLayout { Action { text: "Piper'ı dene"; enabled: !vm.speechBusy; onClicked: backend.speakText("Hello. Welcome to your English lesson.",false) } Action { text: "eSpeak'i dene"; enabled: !vm.speechBusy; onClicked: backend.speakText("Hello. Welcome to your English lesson.",true) } }
                    }
                    }
                    ColumnLayout { visible: vm.view === "memory"; Layout.fillWidth: true
                        Body { text: "Yalnızca senin onayladığın hata notları saklanır. Bunlar sınav puanı değildir." }
                        TextField { id: original; Layout.fillWidth: true; placeholderText: "İlk cümlen" }
                        TextField { id: correction; Layout.fillWidth: true; placeholderText: "Düzeltilmiş cümle" }
                        TextArea { id: explanation; Layout.fillWidth: true; Layout.preferredHeight: 75; placeholderText: "Neden?"; wrapMode: TextEdit.Wrap }
                        Action { text: "Onayla ve kaydet"; onClicked: backend.addNote(original.text,correction.text,explanation.text) }
                        Repeater { model: vm.view === "memory" ? vm.notes : []; delegate: ColumnLayout { required property var modelData; Layout.fillWidth: true
                            Body { text: modelData.original + " → " + modelData.correction + "\n" + modelData.explanation + " · Tekrar: " + modelData.due }
                            RowLayout { Button { text: "Tekrar et"; onClicked: backend.reviewNote(modelData.id,false) } Button { text: "Hatırladım"; onClicked: backend.reviewNote(modelData.id,true) } Button { text: "Sil"; onClicked: backend.deleteNote(modelData.id) } }
                        } }
                    }
                    Action { visible: vm.speechBusy; text: "Ses işlemini iptal et"; onClicked: backend.cancelSpeech() }
                    ColumnLayout { visible: vm.view === "tutor"; Layout.fillWidth: true
                        Body { text: "Öğretmen yanıtlarını bu cihazda üretir. İlk kullanımda Model merkezinden bir Qwen modeli seç." }
                        Body { visible: vm.tutorNote.length>0; text: "Kurs notu · " + vm.tutorNote }
                        ComboBox { id: mode; model: ["Ders öğretmeni","Yazma koçu","Sohbet pratiği"] }
                        TextArea { id: aiInput; Layout.fillWidth: true; Layout.preferredHeight: 120; placeholderText: "Sorunu veya İngilizce yanıtını yaz"; wrapMode: TextEdit.Wrap }
                        RowLayout { Action { text: "Öğretmene gönder"; enabled: !vm.aiBusy && vm.aiModel.length>0 && aiInput.text.trim().length > 0; onClicked: backend.askTutor(["lesson","writing","conversation"][mode.currentIndex],aiInput.text) }
                            Button { text: "İptal"; enabled: vm.aiBusy; onClicked: backend.cancelTutor() } }
                        Body { text: vm.aiText; visible: vm.aiText.length>0 }
                    }
                    RowLayout { visible: vm.view === "today"; Layout.fillWidth: true
                        Label { text: "Günlük süre" }
                        ComboBox { model: [20,30,45,60]; currentIndex: [20,30,45,60].indexOf(vm.minutes); onActivated: backend.setMinutes(Number(currentText)) }
                        Button { text: "Seviye taraması"; onClicked: backend.startPlacement() }
                    }
                    Repeater { model: vm.view === "today" && vm.onboarded ? vm.plan : []
                        delegate: Action { required property var modelData; text: modelData.minutes + " dk · " + modelData.label + " — " + modelData.title; onClicked: backend.openTask(modelData.category,modelData.id) }
                    }
                    ColumnLayout {
                        visible: vm.view === "list" && vm.category === "exam"
                        Layout.fillWidth: true
                        H1 { text: vm.level + " · Seviye sonu"; font.pixelSize: 22 }
                        Body { text: vm.guide.goal }
                        Body { text: "Hazırlık örneği · " + vm.guide.worked }
                        Body { text: "Deneme görevi · " + vm.guide.task }
                        Muted { text: vm.guide.check }
                        Body { text: "Bir form seç. Önce okuma ve dinleme sorularını yanıtla, ardından yaz ve konuş. Geçiş değerlendirmesinde her formun ilk denemesi kullanılır." }
                    }
                    Repeater {
                        model: vm.view === "exam_result" ? vm.examFeedback : []
                        delegate: Body { required property string modelData; text: modelData }
                    }
                    Action {
                        visible: vm.view === "list" && vm.category === "lesson"
                        text: vm.level + " seviye sonu değerlendirmesi"
                        onClicked: backend.browse("exam")
                    }
                    Body { visible: vm.view === "exam_result" || (vm.view === "list" && vm.category === "exam"); text: vm.assessment.passed ? "İç geçiş ölçütü karşılandı (manuel değerlendirici beyanı)." : "Geçiş için kanıt eksik. İlk form: " + (vm.assessment.attempted || 0) + "/" + (vm.assessment.forms || 0) + " · Okuma: " + (vm.assessment.reading || 0) + " · Dinleme: " + (vm.assessment.listening || 0) }
                    ColumnLayout { visible: vm.view === "exam_result"; Layout.fillWidth: true
                        Body { text: "İsteğe bağlı AI değerlendirmesi · Konuşmada yalnızca yazılı transkript incelenir; akustik puan değildir." }
                        RowLayout { Action { text: "Yazmayı değerlendir"; enabled: !vm.aiBusy; onClicked: backend.assessExam("writing") } Action { text: "Transkripti değerlendir"; enabled: !vm.aiBusy; onClicked: backend.assessExam("speaking") } }
                        Action { visible: vm.aiBusy; text: "AI isteğini iptal et"; onClicked: backend.cancelTutor() }
                        Body { text: vm.aiStudyReady ? "Üç farklı ilk formda iç AI çalışma ölçütü karşılandı. Sonraki seviyede çalışmayı deneyebilirsin; doğrulanmış yeterlilik değildir." : "AI destekli geçiş önerisi için üç farklı ilk formda yeterli kanıt ve onaylanmış kayıt transkripti gerekir. Eski veya elle yazılmış kanıtlar pratik olarak kalır." }
                        Repeater { model: vm.view === "exam_result" ? (vm.aiReviews.writing || []) : []; delegate: Body { required property var modelData; text: "Yazma · " + modelData.name + " " + modelData.score + "/3 — " + modelData.feedback + "\nKanıt: " + modelData.quote } }
                        Repeater { model: vm.view === "exam_result" ? (vm.aiReviews.speaking || []) : []; delegate: Body { required property var modelData; text: "Konuşma metni · " + modelData.name + " " + modelData.score + "/3 — " + modelData.feedback + "\nKanıt: " + modelData.quote } }
                    }
                    Body { visible: vm.view === "placement"; text: vm.progress + " — " + vm.prompt }
                    Repeater { model: vm.view === "placement" ? vm.options : []; delegate: Action { required property string modelData; text: modelData; onClicked: backend.placementAnswer(modelData) } }
                    Action { visible: vm.view === "placement"; text: "Bilmiyorum"; onClicked: backend.placementAnswer("") }
                    Body { visible: vm.view === "placement_result"; text: "Öneri: " + vm.placementResult + " · Bu tarama konuşma ve yazma yeterliliği ölçmez." }
                    Action { visible: vm.view === "placement_result"; text: "Bu seviyede çalış"; onClicked: backend.applyPlacement() }
                    Repeater { model: vm.view === "exam_production" ? vm.blocks : []; delegate: Body { required property string modelData; text: modelData } }
                    Repeater { model: vm.view === "detail" ? vm.roleChoices : []; delegate: Action { required property string modelData; text: modelData + " rolünü seç"; onClicked: backend.startRole(modelData) } }
                    ColumnLayout { visible: vm.view === "roleplay"; Layout.fillWidth: true
                        Body { text: vm.roleState.finished ? "Rol çalışması bitti." : (vm.roleState.current || 0) + "/" + (vm.roleState.total || 0) + " · " + (vm.roleState.mine ? "Senin sıran" : "Karşı taraf") }
                        Body { visible: !vm.roleState.finished; text: vm.roleState.line || "" }
                        Action { visible: !vm.roleState.finished; text: "Örnek sesi dinle"; enabled: !vm.speechBusy && !vm.recording; onClicked: backend.playRole() }
                        TextArea { id: roleReply; visible: !!vm.roleState.mine && !vm.roleState.finished; Layout.fillWidth: true; Layout.preferredHeight: 90; placeholderText: "Kendi yanıtını yaz"; wrapMode: TextEdit.Wrap }
                        Action { visible: !!vm.roleState.mine && vm.transcript.length>0; text: "Transkripti yanıt alanına al"; onClicked: roleReply.text=vm.transcript }
                        Action { visible: !vm.roleState.finished; enabled: !vm.recording && !vm.speechBusy && (!vm.roleState.mine || roleReply.text.trim().length>0); text: "Sonraki tur"; onClicked: { backend.advanceRole(roleReply.text); roleReply.clear() } }
                        Action { visible: !!vm.roleState.finished; text: "Konuşma listesine dön"; onClicked: backend.browse("speaking") }
                    }
                    RowLayout { visible: vm.view === "roleplay" || vm.view === "exam_production" || (vm.view === "detail" && vm.category === "speaking"); Layout.fillWidth: true
                        Button { text: vm.recording ? "Kaydı bitir" : "Mikrofonla kaydet"; onClicked: vm.recording ? backend.stopRecording() : backend.startRecording() }
                        Button { text: "Metne dönüştür"; enabled: vm.recordAvailable && !vm.recording && !vm.speechBusy; onClicked: backend.transcribe() }
                        Button { text: "Kaydımı dinle"; enabled: vm.recordAvailable && !vm.recording; onClicked: backend.listenRecording() }
                    }
                    Body { visible: (vm.view === "roleplay" || vm.view === "exam_production" || (vm.view === "detail" && vm.category === "speaking")) && vm.transcript.length>0; text: "Whisper tahmini (kontrol et): " + vm.transcript }
                    Action { visible: vm.view === "exam_production" && vm.transcript.length>0; text: "Transkripti yanıt alanına al (düzenlenebilir)"; onClicked: spoken.text=vm.transcript }
                    Action { visible: vm.view === "detail" && vm.category === "speaking" && vm.transcript.length>0; text: "Transkripti taslağa al"; onClicked: draft.text=vm.transcript }
                    Muted { visible: vm.view === "roleplay" || vm.view === "exam_production" || (vm.view === "detail" && vm.category === "speaking"); text: "Kayıt geçici ve yereldir; başka ekrana geçildiğinde temizlenir. Akustik puan üretilmez." }
                    ColumnLayout { visible: vm.view === "exam_production"; Layout.fillWidth: true
                        TextArea { id: writing; Layout.fillWidth: true; Layout.preferredHeight: 110; placeholderText: "Yazılı yanıt"; wrapMode: TextEdit.Wrap }
                        TextArea { id: spoken; Layout.fillWidth: true; Layout.preferredHeight: 90; placeholderText: "Konuşma kanıtı / dış değerlendirici notu"; wrapMode: TextEdit.Wrap; onTextChanged: confirmTranscript.checked=false }
                        CheckBox { id: confirmTranscript; visible: vm.recordAvailable && vm.transcript.trim().length>0 && spoken.text.trim()===vm.transcript.trim(); text: "Bu transkript kendi ses kaydımla eşleşiyor"; onVisibleChanged: if (!visible) checked=false }
                        Muted { text: "Elle yazılan veya düzenlenen metin pratik için değerlendirilebilir; AI seviye önerisi için onaylanmış kayıt transkripti gerekir." }
                        CheckBox { id: reviewer; text: "Bağımsız değerlendirici puanı (kimlik doğrulanmaz)" }
                        Body { text: "Yazma: görev, düzen, kelime, dilbilgisi. Konuşma: görev, anlaşılabilirlik, dil, iletişim. Her biri 0–3; virgülle dört puan. Öz değerlendirme için boş bırakılabilir." }
                        TextField { id: ws; Layout.fillWidth: true; placeholderText: "Yazma: 2,2,2,2" }
                        TextField { id: ss; Layout.fillWidth: true; placeholderText: "Konuşma: 2,2,2,2" }
                        Action { text: "Sınavı kaydet"; enabled: !vm.recording && !vm.speechBusy; onClicked: backend.submitExam(writing.text,spoken.text,reviewer.checked,ws.text,ss.text,confirmTranscript.visible && confirmTranscript.checked) }
                    }
                    GridLayout {
                        visible: vm.view === "practice"; columns: 2; Layout.fillWidth: true; rowSpacing: 12; columnSpacing: 12
                        Repeater { model: [{label:"Kelime kartları",cat:"vocab"},{label:"Pedagojik soru bankası",cat:"pedagogy"},{label:"Okuma ve dinleme",cat:"immersion"},{label:"Konuşma görevleri",cat:"speaking"},{label:"Kullanım modelleri",cat:"model"},{label:"Seviye sonu değerlendirmesi",cat:"exam"},{label:"Eski soru bankası",cat:"question"},{label:"Bağlam alıştırmaları",cat:"context"}]
                            delegate: Button { required property var modelData; text: modelData.label; Layout.fillWidth: true; Layout.preferredHeight: 65; font.pixelSize: 15; onClicked: backend.browse(modelData.cat) }
                        }
                    }
                    RowLayout { visible: vm.view === "list"; Layout.fillWidth: true
                        TextField { id: search; placeholderText: "Başlık, ifade veya konu ara"; Layout.fillWidth: true; onAccepted: backend.search(text) }
                        Button { text: "Ara"; onClicked: backend.search(search.text) }
                    }
                    Muted { visible: vm.view === "list"; text: vm.total + " kayıt · " + (vm.total ? vm.offset+1 : 0) + "–" + Math.min(vm.offset+60,vm.total) }
                    Repeater { model: vm.view === "list" ? vm.rows : []
                        delegate: Button { required property var modelData; text: modelData.level + "  ·  " + modelData.title; Layout.fillWidth: true; font.pixelSize: 15; onClicked: backend.open(modelData.id) }
                    }
                    RowLayout { visible: vm.view === "list"
                        Button { text: "Önceki"; enabled: vm.offset > 0; onClicked: backend.page(-1) }
                        Button { text: "Sonraki"; enabled: vm.offset+60 < vm.total; onClicked: backend.page(1) }
                    }
                    Button { visible: vm.view === "detail" || vm.view === "quiz" || vm.view === "exam_result" || vm.view === "exam_production" || vm.view === "roleplay"; text: "← Listeye dön"; onClicked: backend.browse(vm.category) }
                    Body { visible: vm.view === "lesson_production"; text: "Konu kontrolünü bitirdin. Aşağıdaki görevi kendi örneğinle yap. Yazılı yanıtını kaydedebilir veya görevi sözlü yapıp ölçütleri kontrol edebilirsin." }
                    Repeater { model: (vm.view === "detail" || vm.view === "quiz" || vm.view === "lesson_production") ? vm.blocks : []
                        delegate: Rectangle { required property string modelData; Layout.fillWidth: true; implicitHeight: detailLabel.implicitHeight + 28; radius: 8; color: "white"; border.color: "#dce5e8"
                            Label { id: detailLabel; anchors.left: parent.left; anchors.right: parent.right; anchors.top: parent.top; anchors.margins: 14; wrapMode: Text.WordWrap; textFormat: Text.PlainText; text: modelData; color: win.ink; font.pixelSize: 17 }
                        }
                    }
                    Muted { visible: vm.view === "detail" && vm.audioHint.length>0; text: vm.audioHint }
                    Action { visible: vm.view === "detail" && vm.audioSetup; text: "Piper modelini kurmak için Model Merkezi"; onClicked: backend.navigate("models") }
                    RowLayout { visible: vm.view === "detail" && vm.audio; Layout.fillWidth: true
                        Action { text: "▶ Baştan dinle"; enabled: !vm.speechBusy && !vm.audioSetup; onClicked: backend.play() }
                        Button { text: vm.paused ? "Sürdür" : "Duraklat"; enabled: vm.playing || vm.paused; onClicked: vm.paused ? backend.resumeAudio() : backend.pauseAudio() }
                    }
                    Muted { visible: vm.view === "detail" && vm.audio; text: vm.ready ? "Dinleme tamamlandı. Sorulara geçebilirsin." : "Soruları açmak için kaydı sonuna kadar dinle." }
                    Action { visible: vm.view === "detail" && vm.category === "exam" && vm.hasExamHistory && vm.examPhase === "reading"; text: "İlk sınav kaydını incele"; onClicked: backend.openFirstExamResult() }
                    Action { visible: vm.view === "detail" && vm.category === "lesson"; text: "Bu dersi öğretmene sor"; enabled: !vm.aiBusy; onClicked: backend.tutorForLesson() }
                    Action {
                        visible: vm.view === "detail" && vm.ready
                        enabled: vm.category !== "lesson" || draft.text.trim().length <= 12000
                        text: vm.lessonPending ? "Üretim görevine devam et" : "Alıştırmayı başlat"
                        onClicked: {
                            if (vm.category === "lesson" && draft.text.trim() && draft.text !== vm.savedDraft)
                                backend.saveDraft(draft.text.trim())
                            backend.startQuiz()
                        }
                    }
                    Action { visible: vm.view === "detail" && (vm.category === "vocab" || vm.category === "speaking") && !vm.revealed; text: "Örneği / cevabı göster"; onClicked: backend.reveal() }
                    RowLayout { visible: vm.view === "detail" && vm.category === "vocab" && vm.revealed && !vm.finished
                        Action { text: "Tekrar etmeliyim"; onClicked: backend.review(false) }
                        Action { text: "Hatırladım"; onClicked: backend.review(true) }
                    }
                    TextArea { id: draft; objectName: "productionDraft"; visible: vm.view === "lesson_production" || (vm.view === "detail" && ["lesson","speaking","immersion"].indexOf(vm.category)>=0); Layout.fillWidth: true; Layout.preferredHeight: 100; placeholderText: "Kendi yanıtını yaz (isteğe bağlı)"; wrapMode: TextEdit.Wrap }
                    Muted { visible: draft.visible && draft.text.trim().length > 12000; text: "Taslağı kaydetmek için 12.000 karaktere kısalt." }
                    Button { visible: draft.visible && vm.view === "detail"; text: "Taslağı kaydet"; enabled: draft.text.trim().length>0 && draft.text.trim().length<=12000; onClicked: { backend.saveDraft(draft.text.trim()) } }
                    CheckBox {
                        id: lessonChecked; objectName: "lessonSelfCheck"; visible: vm.view === "lesson_production"
                        text: "Görevi yaptım ve çıktımı yukarıdaki ölçütlerle kontrol ettim."
                        Layout.fillWidth: true
                    }
                    Action {
                        objectName: "submitLesson"; visible: vm.view === "lesson_production"
                        text: "Dersi tamamla"
                        enabled: draft.text.trim().length <= 12000 && (draft.text.trim().length > 0 || lessonChecked.checked)
                        onClicked: backend.submitLesson(draft.text, lessonChecked.checked)
                    }
                    Button {
                        visible: vm.view === "lesson_production"
                        text: "Kaydet ve daha sonra devam et"
                        enabled: draft.text.trim().length <= 12000
                        onClicked: {
                            if (draft.text.trim() && draft.text !== vm.savedDraft) backend.saveDraft(draft.text.trim())
                            backend.browse("lesson")
                        }
                    }
                    Body { visible: vm.view === "quiz"; text: vm.progress; font.bold: true }
                    Body { visible: vm.view === "quiz" && !vm.finished; text: vm.prompt }
                    Repeater { model: vm.view === "quiz" && !vm.finished ? vm.options : []
                        delegate: Action { required property string modelData; text: modelData; onClicked: backend.answer(modelData) }
                    }
                    RowLayout { visible: vm.view === "quiz" && !vm.finished && vm.options.length===0; Layout.fillWidth: true
                        TextField { id: answer; Layout.fillWidth: true; placeholderText: "Cevabını yaz"; onAccepted: { backend.answer(text); clear() } }
                        Button { text: "Kontrol et"; onClicked: { backend.answer(answer.text); answer.clear() } }
                    }
                    Body { visible: vm.view === "quiz" && vm.feedback.length>0; text: vm.feedback; color: win.accent }
                    Action { visible: vm.view === "quiz" && vm.finished; text: vm.category === "exam" && vm.examPhase === "reading" ? "Dinleme bölümüne geç" : vm.lessonPending ? "Üretim görevine geç" : "Bitir"; onClicked: backend.finish() }
                    Body { visible: vm.view === "profile"; text: "Öğrenci kayıtları yerel SQLite veritabanında saklanır. RC7 yedeğindeki eşleşen dersler, kelime tekrarları, kütüphane ve konuşma geçmişi ile taslaklar aktarılır. Diğer bilgiler arşivlenir." }
                    Action { visible: vm.view === "profile"; text: "RC7 JSON veya SQLite yedeğini aktar"; onClicked: importer.open() }
                    Muted { visible: vm.view === "profile"; text: "Öğrenci veritabanı: " + vm.dataPath }
                    Body { visible: vm.view === "profile"; text: "Çevrimdışı ses arşivi: " + vm.audioRoot }
                    Action { visible: vm.view === "profile"; text: "Ses arşivi klasörünü seç"; onClicked: audioFolder.open() }
                    Action { visible: vm.view === "profile"; text: "Yeni öğrenci veritabanını yedekle"; onClicked: saver.open() }
                    Action { visible: vm.view === "profile"; enabled: !vm.aiBusy && !vm.speechBusy && !vm.downloadBusy && !vm.recording; text: "LinguaTR 9 yedeğini geri yükle"; onClicked: restorer.open() }
                    Action { visible: vm.view === "profile"; text: "Başlangıç taramasına başla"; onClicked: backend.startPlacement() }
                    Muted { visible: vm.view === "profile"; text: "Çalışma kayıtları (aktarılanlar dahil): " + JSON.stringify(vm.stats) }
                    Body { visible: vm.view === "profile"; text: "İçerik envanteri: " + JSON.stringify(vm.counts) }
                    Body { visible: vm.view === "profile"; text: "Temel yerel CLI öğretmeni isteğe bağlı. Yerel model merkezi, Whisper ve Piper CLI bağlantıları mevcut; akustik telaffuz değerlendirmesi henüz yok. Mikrofon kodu fiziksel cihazda test edilmedi. Manuel sınav ve günlük plan yerel çalışır." }
                    Body { visible: vm.message.length>0; text: vm.message; color: win.accent }
                    Item { Layout.preferredHeight: 25 }
                }
            }
        }
    }
}
