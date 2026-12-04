from pathlib import Path

def patch(path, old, new, label):
    file = Path(path)
    source = file.read_text(encoding="utf-8")
    if old not in source:
        raise SystemExit(f"Patch anchor not found in {path}: {label}")
    file.write_text(source.replace(old, new, 1), encoding="utf-8")

# NOVA application identity and default Box64 profile.
patch(
    "app/src/main/java/com/winlator/MainActivity.java",
    'preferences = PreferenceManager.getDefaultSharedPreferences(this);',
    'preferences = PreferenceManager.getDefaultSharedPreferences(this);\n        if (!preferences.contains("box64_preset")) preferences.edit().putString("box64_preset", "PERFORMANCE").apply();',
    "default Box64 preset"
)

# Create a real Winlator container once RootFS is ready and the user has none.
patch(
    "app/src/main/java/com/winlator/ContainersFragment.java",
    "import android.widget.TextView;",
    "import android.widget.TextView;\nimport android.widget.Toast;",
    "Toast import"
)
patch(
    "app/src/main/java/com/winlator/ContainersFragment.java",
    "import com.winlator.container.Container;",
    "import com.winlator.box64.Box64Preset;\nimport com.winlator.container.Container;\nimport com.winlator.container.GraphicsDrivers;",
    "container profile imports"
)
patch(
    "app/src/main/java/com/winlator/ContainersFragment.java",
    "import java.util.List;",
    "import java.util.List;\nimport org.json.JSONException;\nimport org.json.JSONObject;",
    "JSON imports"
)
patch(
    "app/src/main/java/com/winlator/ContainersFragment.java",
    "        manager = new ContainerManager(getContext());\n        loadContainersList();",
    "        manager = new ContainerManager(getContext());\n        loadContainersList();\n        ensureDefaultContainer();",
    "first-run container hook"
)

method = """    private void ensureDefaultContainer() {
        if (!RootFS.find(requireContext()).isValid() || !manager.getContainers().isEmpty()) return;
        android.content.SharedPreferences novaPrefs = requireContext().getSharedPreferences("nova_winlator", Context.MODE_PRIVATE);
        if (novaPrefs.getBoolean("nova_container_initialized", false)) return;

        try {
            JSONObject data = new JSONObject();
            String cpuList = Container.getFallbackCPUList();
            data.put("name", "NOVA RTX 5090");
            data.put("screenSize", Container.DEFAULT_SCREEN_SIZE);
            data.put("envVars", Container.DEFAULT_ENV_VARS);
            data.put("cpuList", cpuList);
            data.put("cpuListWoW64", cpuList);
            data.put("graphicsDriver", GraphicsDrivers.getDefaultDriver(requireContext()));
            data.put("dxwrapper", Container.DEFAULT_DXWRAPPER);
            data.put("audioDriver", Container.DEFAULT_AUDIO_DRIVER);
            data.put("wincomponents", Container.DEFAULT_WINCOMPONENTS);
            data.put("drives", Container.DEFAULT_DRIVES);
            data.put("hudMode", 0);
            data.put("startupSelection", Container.STARTUP_SELECTION_ESSENTIAL);
            data.put("box64Preset", Box64Preset.PERFORMANCE);

            preloaderDialog.show(R.string.creating_container);
            manager.createContainerAsync(data, (container) -> {
                preloaderDialog.close();
                if (container != null) {
                    novaPrefs.edit().putBoolean("nova_container_initialized", true).apply();
                    loadContainersList();
                }
                else {
                    Toast.makeText(requireContext(), "NOVA container oluşturulamadı. Sistem dosyalarının kurulumunu kontrol edin.", Toast.LENGTH_LONG).show();
                }
            });
        }
        catch (JSONException e) {
            Toast.makeText(requireContext(), "NOVA container ayarları hazırlanamadı.", Toast.LENGTH_LONG).show();
        }
    }

"""
patch(
    "app/src/main/java/com/winlator/ContainersFragment.java",
    "    private void loadContainersList() {",
    method + "    private void loadContainersList() {",
    "auto-create method"
)
patch(
    "app/src/main/java/com/winlator/ContainersFragment.java",
    "        recyclerView.setAdapter(new ContainersAdapter(containers));\n        if (containers.isEmpty()) emptyTextView.setVisibility(View.VISIBLE);",
    "        recyclerView.setAdapter(new ContainersAdapter(containers));\n        emptyTextView.setVisibility(containers.isEmpty() ? View.VISIBLE : View.GONE);",
    "empty-state visibility"
)

# Refresh the containers screen after first-time RootFS extraction completes.
patch(
    "app/src/main/java/com/winlator/xenvironment/RootFSInstaller.java",
    "import com.winlator.MainActivity;",
    "import com.winlator.ContainersFragment;\nimport com.winlator.MainActivity;",
    "containers fragment import"
)
patch(
    "app/src/main/java/com/winlator/xenvironment/RootFSInstaller.java",
    """                resetContainerRFSVersions(activity);
            }
            else AppUtils.showToast(activity, R.string.unable_to_install_system_files);""",
    """                resetContainerRFSVersions(activity);
                activity.runOnUiThread(() -> {
                    if (activity.getSupportFragmentManager().findFragmentById(R.id.FLFragmentContainer) instanceof ContainersFragment) {
                        activity.showFragment(new ContainersFragment());
                    }
                });
            }
            else AppUtils.showToast(activity, R.string.unable_to_install_system_files);""",
    "refresh after RootFS installation"
)

# App label.
patch(
    "app/src/main/res/values/strings.xml",
    '<string name="app_name">Winlator</string>',
    '<string name="app_name">NOVA WINLATOR</string>',
    "application label"
)

print("NOVA first-run container integration applied.")
