from pathlib import Path
import re

p = Path("lib/main.dart")
s = p.read_text(encoding="utf-8")

pubspec = Path("pubspec.yaml")
if pubspec.exists():
    y = pubspec.read_text(encoding="utf-8")
    if "image_picker:" not in y:
        y = y.replace("dependencies:\n", "dependencies:\n  image_picker: ^1.2.0\n", 1)
    if "jitsi_meet_flutter_sdk:" not in y:
        y = y.replace("dependencies:\n", "dependencies:\n  jitsi_meet_flutter_sdk: ^13.3.4\n", 1)
    pubspec.write_text(y, encoding="utf-8")

for imp in [
    "import 'dart:io';\n",
    "import 'package:image_picker/image_picker.dart';\n",
    "import 'package:jitsi_meet_flutter_sdk/jitsi_meet_flutter_sdk.dart';\n",
]:
    if imp.strip() not in s:
        m = re.search(r"(import .*?;\n)+", s)
        if m:
            s = s[:m.end()] + imp + s[m.end():]
        else:
            s = imp + s

features = r'''
class ZynoraStoriesPage extends StatefulWidget {
  const ZynoraStoriesPage({super.key});

  @override
  State<ZynoraStoriesPage> createState() => _ZynoraStoriesPageState();
}

class _ZynoraStoriesPageState extends State<ZynoraStoriesPage> {
  final _picker = ImagePicker();
  bool _loading = true;
  List<Map<String, dynamic>> _stories = [];

  @override
  void initState() {
    super.initState();
    _loadStories();
  }

  Future<void> _loadStories() async {
    try {
      final storage = Supabase.instance.client.storage.from('stories');
      final folders = await storage.list();
      final items = <Map<String, dynamic>>[];
      for (final folder in folders) {
        if (folder.id != null) {
          final files = await storage.list(path: folder.name);
          for (final file in files) {
            if (file.id == null) continue;
            final stamp = int.tryParse(file.name.split('_').first) ?? 0;
            if (stamp != 0 && DateTime.now().millisecondsSinceEpoch - stamp < const Duration(hours: 24).inMilliseconds) {
              items.add({
                'url': storage.getPublicUrl('\${folder.name}/\${file.name}'),
                'name': folder.name,
                'created': stamp,
              });
            }
          }
        }
      }
      items.sort((a, b) => (b['created'] as int).compareTo(a['created'] as int));
      if (mounted) setState(() => _stories = items);
    } catch (_) {
      // The bucket is configured separately in Supabase.
    } finally {
      if (mounted) setState(() => _loading = false);
    }
  }

  Future<void> _addStory() async {
    final picked = await _picker.pickImage(source: ImageSource.gallery, imageQuality: 85);
    if (picked == null) return;
    final user = Supabase.instance.client.auth.currentUser;
    if (user == null) return;
    try {
      setState(() => _loading = true);
      final bytes = await picked.readAsBytes();
      final fileName = '\${DateTime.now().millisecondsSinceEpoch}_\${user.id}.jpg';
      final path = '\${user.id}/\$fileName';
      await Supabase.instance.client.storage.from('stories').uploadBinary(
        path,
        bytes,
        fileOptions: const FileOptions(contentType: 'image/jpeg', cacheControl: '3600'),
      );
      await _loadStories();
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(const SnackBar(content: Text('Story publiée pour 24 h.')));
      }
    } catch (_) {
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(const SnackBar(content: Text('Impossible de publier la story. Vérifie le bucket stories dans Supabase.')));
      }
    } finally {
      if (mounted) setState(() => _loading = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('Stories'),
        actions: [
          IconButton(onPressed: _addStory, icon: const Icon(Icons.add_circle_outline)),
        ],
      ),
      body: _loading
          ? const Center(child: CircularProgressIndicator())
          : _stories.isEmpty
              ? Center(
                  child: Column(mainAxisSize: MainAxisSize.min, children: [
                    const Icon(Icons.auto_stories_outlined, size: 56),
                    const SizedBox(height: 12),
                    const Text('Aucune story pour le moment.'),
                    const SizedBox(height: 16),
                    FilledButton.icon(onPressed: _addStory, icon: const Icon(Icons.add), label: const Text('Ajouter une story')),
                  ]),
                )
              : GridView.builder(
                  padding: const EdgeInsets.all(12),
                  gridDelegate: const SliverGridDelegateWithFixedCrossAxisCount(
                    crossAxisCount: 2, crossAxisSpacing: 10, mainAxisSpacing: 10, childAspectRatio: .72,
                  ),
                  itemCount: _stories.length,
                  itemBuilder: (context, index) {
                    final story = _stories[index];
                    return GestureDetector(
                      onTap: () => showDialog(
                        context: context,
                        builder: (_) => Dialog(
                          child: InteractiveViewer(child: Image.network(story['url'], fit: BoxFit.contain)),
                        ),
                      ),
                      child: ClipRRect(
                        borderRadius: BorderRadius.circular(18),
                        child: Image.network(story['url'], fit: BoxFit.cover,
                          errorBuilder: (_, __, ___) => const Center(child: Icon(Icons.broken_image_outlined))),
                      ),
                    );
                  },
                ),
      floatingActionButton: FloatingActionButton(
        onPressed: _addStory,
        child: const Icon(Icons.add),
      ),
    );
  }
}

class ZynoraVideoCallPage extends StatefulWidget {
  const ZynoraVideoCallPage({super.key});

  @override
  State<ZynoraVideoCallPage> createState() => _ZynoraVideoCallPageState();
}

class _ZynoraVideoCallPageState extends State<ZynoraVideoCallPage> {
  final _roomController = TextEditingController();

  Future<void> _join() async {
    final room = _roomController.text.trim();
    if (room.isEmpty) return;
    final user = Supabase.instance.client.auth.currentUser;
    final jitsi = JitsiMeet();
    final options = JitsiMeetConferenceOptions(
      serverURL: 'https://meet.jit.si',
      room: 'zynora-$room',
      userInfo: JitsiMeetUserInfo(
        displayName: user?.email ?? user?.phone ?? 'Utilisateur Zynora',
      ),
      configOverrides: {
        'startWithAudioMuted': false,
        'startWithVideoMuted': false,
        'prejoinPageEnabled': true,
      },
      featureFlags: {
        'welcomepage.enabled': false,
        'prejoinpage.enabled': true,
      },
    );
    await jitsi.join(options);
  }

  @override
  void dispose() {
    _roomController.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Appel vidéo')),
      body: Padding(
        padding: const EdgeInsets.all(24),
        child: Column(mainAxisAlignment: MainAxisAlignment.center, children: [
          const Icon(Icons.video_call_outlined, size: 72),
          const SizedBox(height: 20),
          const Text('Entre le code de la personne à appeler. Les deux personnes doivent utiliser le même code.', textAlign: TextAlign.center),
          const SizedBox(height: 20),
          TextField(
            controller: _roomController,
            decoration: const InputDecoration(
              labelText: 'Code de l’appel',
              hintText: 'Ex. william-123',
              border: OutlineInputBorder(),
            ),
          ),
          const SizedBox(height: 16),
          SizedBox(
            width: double.infinity,
            child: FilledButton.icon(
              onPressed: _join,
              icon: const Icon(Icons.videocam),
              label: const Text('Démarrer l’appel vidéo'),
            ),
          ),
        ]),
      ),
    );
  }
}
'''

if "class ZynoraStoriesPage" not in s:
    s += "\n\n" + features

home_start = s.find("class HomePage")
home_end = s.find("\nclass ", home_start + 10) if home_start >= 0 else -1
if home_end < 0:
    home_end = len(s)
home = s[home_start:home_end] if home_start >= 0 else ""
if home and "ZynoraStoriesPage" not in home:
    appbar = home.find("AppBar(")
    if appbar >= 0 and "actions:" not in home[appbar:]:
        insert_at = appbar + len("AppBar(")
        home = home[:insert_at] + """
      actions: [
        IconButton(
          tooltip: 'Stories',
          icon: const Icon(Icons.auto_stories_outlined),
          onPressed: () => Navigator.of(context).push(
            MaterialPageRoute(builder: (_) => const ZynoraStoriesPage()),
          ),
        ),
        IconButton(
          tooltip: 'Appel vidéo',
          icon: const Icon(Icons.video_call_outlined),
          onPressed: () => Navigator.of(context).push(
            MaterialPageRoute(builder: (_) => const ZynoraVideoCallPage()),
          ),
        ),
      ],
""" + home[insert_at:]
        s = s[:home_start] + home + s[home_end:]


# Replace any older/incomplete Stories screen with one deterministic implementation.
stories = r'''
class ZynoraStoriesPage extends StatefulWidget {
  const ZynoraStoriesPage({super.key});
  @override
  State<ZynoraStoriesPage> createState() => _ZynoraStoriesPageState();
}

class _ZynoraStoriesPageState extends State<ZynoraStoriesPage> {
  final _picker = ImagePicker();
  bool _loading = false;
  Future<void> _addStory() async {
    final picked = await _picker.pickImage(source: ImageSource.gallery, imageQuality: 85);
    if (picked == null) return;
    final user = Supabase.instance.client.auth.currentUser;
    if (user == null) {
      if (mounted) ScaffoldMessenger.of(context).showSnackBar(const SnackBar(content: Text('Connecte-toi pour publier une story.')));
      return;
    }
    setState(() => _loading = true);
    try {
      final bytes = await picked.readAsBytes();
      final path = '${user.id}/${DateTime.now().millisecondsSinceEpoch}.jpg';
      await Supabase.instance.client.storage.from('stories').uploadBinary(
        path, bytes,
        fileOptions: const FileOptions(contentType: 'image/jpeg', upsert: false),
      );
      if (mounted) ScaffoldMessenger.of(context).showSnackBar(const SnackBar(content: Text('Story publiée !')));
    } catch (e) {
      if (mounted) ScaffoldMessenger.of(context).showSnackBar(const SnackBar(content: Text('Publication impossible. Vérifie le bucket stories dans Supabase.')));
    } finally {
      if (mounted) setState(() => _loading = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Stories')),
      body: Center(
        child: _loading
          ? const CircularProgressIndicator()
          : Column(mainAxisSize: MainAxisSize.min, children: [
              const Icon(Icons.auto_stories_outlined, size: 58),
              const SizedBox(height: 12),
              const Text('Partage un moment avec ta communauté.'),
              const SizedBox(height: 16),
              FilledButton.icon(onPressed: _addStory, icon: const Icon(Icons.add), label: const Text('Ajouter une story')),
            ]),
      ),
      floatingActionButton: FloatingActionButton(onPressed: _addStory, child: const Icon(Icons.add)),
    );
  }
}

'''
# Remove every stale/generated Stories block and insert exactly one deterministic version.
s = re.sub(
    r"class ZynoraStoriesPage extends StatefulWidget\s*\{.*?(?=class ZynoraVideoCallPage|\Z)",
    "",
    s,
    flags=re.S,
)
s = s.rstrip() + "\n\n" + stories

# Remove stale references from older generator versions, but only from
# the video-call screen so login recovery remains intact.
m = re.search(r"class\s+ZynoraVideoCallPage.*?(?=\nclass\s+|\Z)", s, flags=re.S)
if m:
    block = m.group(0)
    block = re.sub(r"(?m)^\s*onPressed:\s*forgotPassword\s*,\s*$", "", block)
    block = block.replace("onPressed: forgotPassword,", "")
    if "forgotPassword" in block:
        raise SystemExit("Unsafe stale forgotPassword reference remains in video-call screen.")
    s = s[:m.start()] + block + s[m.end():]


p.write_text(s, encoding="utf-8")
print("Social features patch completed.")
