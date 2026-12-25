"""UE 5.4+. BELUM PERNAH DIJALANKAN. Jalankan lewat Tools > Execute Python Script.
Isi ROOT dan SEQ. Mengimpor semua WAV dan menaruh track transformasi di sequence."""
import unreal, os, glob
ROOT = r"C:/path/ke/NEXUS01_SOUND_LIBRARY"
SEQ = "/Game/NEXUS01/Sequences/SEQ_005_TRANSFORMATION"   # memakai clip Car_To_Robot, mulai frame 0
for wav in glob.glob(os.path.join(ROOT, "processed_sfx", "*", "*.wav")):
    t = unreal.AssetImportTask()
    t.filename = wav
    t.destination_path = "/Game/NEXUS01/Audio/" + os.path.basename(os.path.dirname(wav))
    t.automated = True
    t.save = True
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t])
seq = unreal.EditorAssetLibrary.load_asset(SEQ)
if seq:
    sound = unreal.EditorAssetLibrary.load_asset("/Game/NEXUS01/Audio/transformation/NX01_SEQ_Car_To_Robot")
    section = seq.add_track(unreal.MovieSceneAudioTrack).add_section()
    section.set_range(0, 468)
    section.set_sound(sound)
    unreal.EditorAssetLibrary.save_loaded_asset(seq)
