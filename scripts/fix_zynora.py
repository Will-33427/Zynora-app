from pathlib import Path
import re

p = Path("lib/main.dart")
s = p.read_text(encoding="utf-8")

home = r"""class HomeContent extends StatefulWidget {
  const HomeContent({super.key});
  @override
  State<HomeContent> createState() => _HomeContentState();
}

class _HomeContentState extends State<HomeContent> {
  DateTime? birthDate;
  String musicMood = 'Chill';
  String? latestMoment;

  String _zodiac(DateTime date) {
    final m = date.month, d = date.day;
    if ((m == 3 && d >= 21) || (m == 4 && d <= 19)) return 'Bélier ♈';
    if ((m == 4 && d >= 20) || (m == 5 && d <= 20)) return 'Taureau ♉';
    if ((m == 5 && d >= 21) || (m == 6 && d <= 20)) return 'Gémeaux ♊';
    if ((m == 6 && d >= 21) || (m == 7 && d <= 22)) return 'Cancer ♋';
    if ((m == 7 && d >= 23) || (m == 8 && d <= 22)) return 'Lion ♌';
    if ((m == 8 && d >= 23) || (m == 9 && d <= 22)) return 'Vierge ♍';
    if ((m == 9 && d >= 23) || (m == 10 && d <= 22)) return 'Balance ♎';
    if ((m == 10 && d >= 23) || (m == 11 && d <= 21)) return 'Scorpion ♏';
    if ((m == 11 && d >= 22) || (m == 12 && d <= 21)) return 'Sagittaire ♐';
    if ((m == 12 && d >= 22) || (m == 1 && d <= 19)) return 'Capricorne ♑';
    if ((m == 1 && d >= 20) || (m == 2 && d <= 18)) return 'Verseau ♒';
    return 'Poissons ♓';
  }

  Future<void> _openHoroscope() async {
    final picked = await showDatePicker(
      context: context,
      initialDate: birthDate ?? DateTime(2005, 1, 1),
      firstDate: DateTime(1940),
      lastDate: DateTime.now(),
      helpText: 'Ta date de naissance',
    );
    if (picked == null) return;
    setState(() => birthDate = picked);
    if (!mounted) return;
    final sign = _zodiac(picked);
    showDialog(
      context: context,
      builder: (context) => AlertDialog(
        backgroundColor: const Color(0xFF160B24),
        title: Text('Horoscope du jour • ' + sign),
        content: const Text(
          'Amour 💕 : une belle énergie pour communiquer et te rapprocher des personnes importantes.\n\n'
          'Travail / études 📚 : avance étape par étape, tu seras plus efficace en restant concentré.\n\n'
          'Argent 💰 : évite les dépenses impulsifs aujourd’hui.\n\n'
          'Chance ✨ : 8/10\n\n'
          'Conseil 💜 : fais confiance à ton intuition, mais prends le temps de réfléchir.',
          style: TextStyle(height: 1.5),
        ),
        actions: [
          TextButton(onPressed: () => Navigator.pop(context), child: const Text('Fermer')),
        ],
      ),
    );
  }

  void _openGames() {
    final questions = <String>[
      'Qui est le plus susceptible de répondre en premier ? 😄',
      'Qui de vous deux est le plus romantique ? 💕',
      'Tu préfères : appel vidéo ou sortie ensemble ? 🎥',
      'Qui choisirait une aventure spontanée ? 🌍',
      'Quel est ton petit défaut le plus drôle ? 😂',
    ];
    var index = 0;
    showModalBottomSheet(
      context: context,
      isScrollControlled: true,
      backgroundColor: const Color(0xFF12091B),
      builder: (sheetContext) => StatefulBuilder(
        builder: (context, setSheetState) => SafeArea(
          child: Padding(
            padding: const EdgeInsets.fromLTRB(20, 20, 20, 30),
            child: Column(
              mainAxisSize: MainAxisSize.min,
              children: [
                const Icon(Icons.sports_esports_rounded, size: 42, color: Color(0xFFB44CFF)),
                const SizedBox(height: 8),
                const Text('Mini-jeux à deux', style: TextStyle(fontSize: 23, fontWeight: FontWeight.w900)),
                const SizedBox(height: 18),
                Container(
                  width: double.infinity,
                  padding: const EdgeInsets.all(20),
                  decoration: BoxDecoration(
                    borderRadius: BorderRadius.circular(22),
                    gradient: const LinearGradient(colors: [Color(0xFF24113C), Color(0xFF10071B)]),
                    border: Border.all(color: Color(0x59B44CFF)),
                  ),
                  child: Text(
                    questions[index],
                    textAlign: TextAlign.center,
                    style: const TextStyle(fontSize: 19, fontWeight: FontWeight.w800, height: 1.35),
                  ),
                ),
                const SizedBox(height: 18),
                SizedBox(
                  width: double.infinity,
                  child: OutlinedButton(
                    onPressed: () => setSheetState(() => index = (index + 1) % questions.length),
                    child: const Text('Question suivante'),
                  ),
                ),
                const SizedBox(height: 6),
                Text('Question ' + (index + 1).toString() + '/' + questions.length.toString(),
                    style: const TextStyle(color: Colors.white54)),
              ],
            ),
          ),
        ),
      ),
    );
  }

  void _openPersonalityMatch() {
    final questions = <String, List<String>>{
      'Ton week-end idéal ?': ['Sortir et rencontrer du monde', 'Rester tranquille', 'Découvrir un nouvel endroit'],
      'Ta façon de communiquer ?': ['Appels et messages', 'Messages surtout', 'Selon mon humeur'],
      'Ce qui compte le plus ?': ['Humour et spontanéité', 'Confiance et écoute', 'Ambition et projets'],
      'Ta vibe préférée ?': ['Hype et aventure', 'Chill et douceur', 'Créativité et découverte'],
    };
    final answers = <String, String>{};
    showDialog(
      context: context,
      builder: (dialogContext) => StatefulBuilder(
        builder: (context, setDialogState) => AlertDialog(
          backgroundColor: const Color(0xFF160B24),
          title: const Text('Match de personnalité 💜'),
          content: SizedBox(
            width: double.maxFinite,
            child: ListView(
              shrinkWrap: true,
              children: questions.entries.map((entry) => Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(entry.key, style: const TextStyle(fontWeight: FontWeight.w800)),
                  ...entry.value.map((choice) => RadioListTile<String>(
                    dense: true,
                    contentPadding: EdgeInsets.zero,
                    title: Text(choice, style: const TextStyle(fontSize: 13)),
                    value: choice,
                    groupValue: answers[entry.key],
                    onChanged: (value) => setDialogState(() => answers[entry.key] = value!),
                  )),
                  const Divider(color: Colors.white12),
                ],
              )).toList(),
            ),
          ),
          actions: [
            TextButton(onPressed: () => Navigator.pop(dialogContext), child: const Text('Plus tard')),
            FilledButton(
              onPressed: answers.length == questions.length ? () {
                Navigator.pop(dialogContext);
                showDialog(
                  context: context,
                  builder: (resultContext) => AlertDialog(
                    backgroundColor: const Color(0xFF160B24),
                    title: const Text('Ton profil de personnalité ✨'),
                    content: const Text('Ton profil est prêt ! Zynora pourra comparer tes réponses avec celles des autres membres lorsque les profils seront connectés.'),
                    actions: [TextButton(onPressed: () => Navigator.pop(resultContext), child: const Text('Compris'))],
                  ),
                );
              } : null,
              child: const Text('Voir mon profil'),
            ),
          ],
        ),
      ),
    );
  }

  void _openChallenges() {
    final challenges = <String>[
      'Envoie un compliment sincère à quelqu’un 💜',
      'Découvre un profil qui partage tes centres d’intérêt 🔎',
      'Réponds à une question pour mieux te présenter ✨',
      'Partage ta Vibe du jour 🎭',
    ];
    final completed = <int>{};
    showModalBottomSheet(
      context: context,
      isScrollControlled: true,
      backgroundColor: const Color(0xFF12091B),
      builder: (sheetContext) => StatefulBuilder(
        builder: (context, setSheetState) => SafeArea(
          child: Padding(
            padding: const EdgeInsets.fromLTRB(18, 18, 18, 28),
            child: Column(
              mainAxisSize: MainAxisSize.min,
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                const Text('Zynora Challenges 🏆', style: TextStyle(fontSize: 22, fontWeight: FontWeight.w900)),
                const SizedBox(height: 6),
                Text('\${completed.length}/\${challenges.length} défis cochés • \${completed.length * 10} XP affichés',
                  style: const TextStyle(color: Color(0xFFCE9BFF))),
                const SizedBox(height: 14),
                ...List.generate(challenges.length, (i) => CheckboxListTile(
                  value: completed.contains(i),
                  activeColor: const Color(0xFFB44CFF),
                  contentPadding: EdgeInsets.zero,
                  title: Text(challenges[i], style: const TextStyle(fontSize: 14)),
                  subtitle: const Text('+10 XP', style: TextStyle(color: Colors.white54)),
                  onChanged: (value) => setSheetState(() {
                    if (value == true) { completed.add(i); } else { completed.remove(i); }
                  }),
                )),
                const SizedBox(height: 8),
                const Text('Les XP sont une démonstration locale : ils ne sont pas encore enregistrés sur un compte.',
                  style: TextStyle(color: Colors.white54, fontSize: 11)),
              ],
            ),
          ),
        ),
      ),
    );
  }

  void _openMusicMood() {
    const moods = ['Chill 🌙', 'Love 💜', 'Sad 💧', 'Hype 🔥', 'Good Vibes ☀️', 'Motivation 🚀', 'Party 🎉', 'Focus 📚'];
    showModalBottomSheet(
      context: context,
      backgroundColor: const Color(0xFF12091B),
      builder: (sheetContext) => StatefulBuilder(
        builder: (context, setSheetState) => SafeArea(
          child: Padding(
            padding: const EdgeInsets.all(20),
            child: Column(
              mainAxisSize: MainAxisSize.min,
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                const Text('Mood Musique 🎧', style: TextStyle(fontSize: 22, fontWeight: FontWeight.w900)),
                const SizedBox(height: 8),
                const Text('Quelle ambiance te ressemble aujourd’hui ?', style: TextStyle(color: Colors.white70)),
                const SizedBox(height: 14),
                Wrap(
                  spacing: 8,
                  runSpacing: 8,
                  children: moods.map((mood) => ChoiceChip(
                    label: Text(mood),
                    selected: musicMood == mood,
                    onSelected: (_) => setSheetState(() => musicMood = mood),
                    selectedColor: const Color(0xFF6D2BB5),
                    backgroundColor: const Color(0xFF24113C),
                    labelStyle: const TextStyle(color: Colors.white),
                  )).toList(),
                ),
                const SizedBox(height: 16),
                SizedBox(
                  width: double.infinity,
                  child: FilledButton(
                    onPressed: () {
                      setState(() {});
                      Navigator.pop(sheetContext);
                      _toast(context, 'Ta mood musicale est enregistrée 💜');
                    },
                    child: const Text('Enregistrer ma vibe'),
                  ),
                ),
                const SizedBox(height: 6),
                const Text('Sélection de mood uniquement : aucun morceau n’est diffusé dans cette version.',
                  style: TextStyle(color: Colors.white54, fontSize: 11)),
              ],
            ),
          ),
        ),
      ),
    );
  }

  void _openMoments() {
    String draft = latestMoment ?? '';
    showDialog(
      context: context,
      builder: (dialogContext) => StatefulBuilder(
        builder: (context, setDialogState) => AlertDialog(
          backgroundColor: const Color(0xFF160B24),
          title: const Text('Zynora Moments ✨'),
          content: Column(
            mainAxisSize: MainAxisSize.min,
            children: [
              const Text('Partage une pensée ou une question avec ta communauté. Les Moments sont prévus pour 24 heures.',
                style: TextStyle(color: Colors.white70)),
              const SizedBox(height: 12),
              TextField(
                maxLength: 180,
                maxLines: 3,
                onChanged: (value) => draft = value,
                decoration: const InputDecoration(
                  hintText: 'Qu’est-ce qui te passe par la tête ?',
                  filled: true,
                ),
              ),
            ],
          ),
          actions: [
            TextButton(onPressed: () => Navigator.pop(dialogContext), child: const Text('Annuler')),
            FilledButton(
              onPressed: () {
                if (draft.trim().isEmpty) return;
                setState(() => latestMoment = draft.trim());
                Navigator.pop(dialogContext);
                _toast(context, 'Ton Moment est prêt 💜');
              },
              child: const Text('Partager'),
            ),
          ],
        ),
      ),
    );
  }

  Widget _featureCard({required IconData icon, required String title, required String subtitle, required VoidCallback onTap}) {
    return InkWell(
      onTap: onTap,
      borderRadius: BorderRadius.circular(20),
      child: Container(
        padding: const EdgeInsets.all(16),
        decoration: BoxDecoration(
          borderRadius: BorderRadius.circular(20),
          color: const Color(0xFF170A24),
          border: Border.all(color: const Color(0x3DB44CFF)),
        ),
        child: Row(
          children: [
            Container(
              width: 48, height: 48,
              decoration: BoxDecoration(color: const Color(0x2EB44CFF), borderRadius: BorderRadius.circular(15)),
              child: Icon(icon, color: const Color(0xFFB44CFF)),
            ),
            const SizedBox(width: 13),
            Expanded(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(title, style: const TextStyle(fontWeight: FontWeight.w900, fontSize: 16)),
                  const SizedBox(height: 3),
                  Text(subtitle, style: const TextStyle(color: Colors.white60)),
                ],
              ),
            ),
            const Icon(Icons.chevron_right_rounded, color: Colors.white54),
          ],
        ),
      ),
    );
  }

  void _toast(BuildContext context, String message) {
    ScaffoldMessenger.of(context).showSnackBar(
      SnackBar(content: Text(message), behavior: SnackBarBehavior.floating),
    );
  }

  @override
  Widget build(BuildContext context) {
    return ListView(
      padding: const EdgeInsets.fromLTRB(16, 16, 16, 120),
      children: [
        Container(
          padding: const EdgeInsets.all(20),
          decoration: BoxDecoration(
            borderRadius: BorderRadius.circular(24),
            gradient: const LinearGradient(
              colors: [Color(0xFF24113C), Color(0xFF10071B)],
              begin: Alignment.topLeft,
              end: Alignment.bottomRight,
            ),
            border: Border.all(color: const Color(0x59B44CFF)),
          ),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              const Text('Trouvez votre\nmoitié sur Z', style: TextStyle(fontSize: 26, fontWeight: FontWeight.w900)),
              const SizedBox(height: 8),
              const Text('Des connexions qui vous ressemblent.', style: TextStyle(color: Colors.white70)),
              const SizedBox(height: 18),
              FilledButton(onPressed: () => _toast(context, 'Découvrir les profils'), child: const Text('Commencer →')),
            ],
          ),
        ),
        const SizedBox(height: 20),
        const Text('Nouveautés Zynora', style: TextStyle(fontSize: 20, fontWeight: FontWeight.w900)),
        const SizedBox(height: 12),
        _featureCard(
          icon: Icons.auto_awesome,
          title: 'Horoscope quotidien',
          subtitle: birthDate == null ? 'Découvre ton signe et ton horoscope' : 'Ton signe : ' + _zodiac(birthDate!),
          onTap: _openHoroscope,
        ),
        const SizedBox(height: 12),
        _featureCard(
          icon: Icons.sports_esports_rounded,
          title: 'Mini-jeux à deux',
          subtitle: 'Questions, défis et moments fun',
          onTap: _openGames,
        ),
        const SizedBox(height: 12),
        _featureCard(
          icon: Icons.favorite_rounded,
          title: 'Match de personnalité',
          subtitle: 'Découvre ton profil et tes affinités',
          onTap: _openPersonalityMatch,
        ),
        const SizedBox(height: 12),
        _featureCard(
          icon: Icons.emoji_events_rounded,
          title: 'Zynora Challenges',
          subtitle: 'Défis quotidiens et XP',
          onTap: _openChallenges,
        ),
        const SizedBox(height: 12),
        _featureCard(
          icon: Icons.headphones_rounded,
          title: 'Mood Musique',
          subtitle: 'Ta vibe musicale : ' + musicMood,
          onTap: _openMusicMood,
        ),
        const SizedBox(height: 12),
        _featureCard(
          icon: Icons.auto_awesome_mosaic_rounded,
          title: 'Zynora Moments',
          subtitle: latestMoment == null ? 'Partage un moment avec la communauté' : latestMoment!,
          onTap: _openMoments,
        ),
        const SizedBox(height: 22),
        const Text('Profils pour vous', style: TextStyle(fontSize: 20, fontWeight: FontWeight.w900)),
        const SizedBox(height: 12),
        const MiniProfile(name: 'Amina', age: 22, match: 94),
        const SizedBox(height: 14),
        const MiniProfile(name: 'Sarah', age: 24, match: 89),
      ],
    );
  }
}

"""
profile = r"""class MiniProfile extends StatelessWidget {
  final String name;
  final int age;
  final int match;

  const MiniProfile({super.key, required this.name, required this.age, required this.match});

  @override
  Widget build(BuildContext context) {
    return Container(
      height: 230,
      decoration: BoxDecoration(
        borderRadius: BorderRadius.circular(22),
        gradient: const LinearGradient(
          colors: [Color(0xFF24113C), Color(0xFF10071B)],
          begin: Alignment.topCenter,
          end: Alignment.bottomCenter,
        ),
        border: Border.all(color: const Color(0x59B44CFF)),
      ),
      child: Stack(
        children: [
          const Center(child: Icon(Icons.person, size: 75, color: Colors.white30)),
          Positioned(
            top: 10, right: 10,
            child: CircleAvatar(
              radius: 15,
              backgroundColor: const Color(0xFFB44CFF),
              child: const Icon(Icons.check, size: 17),
            ),
          ),
          Positioned(
            left: 12, bottom: 12,
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(name + ' 💕', style: const TextStyle(fontWeight: FontWeight.w900, fontSize: 17)),
                Text(age.toString() + ' ans • Kinshasa', style: const TextStyle(color: Colors.white60)),
              ],
            ),
          ),
          Positioned(
            right: 10, bottom: 12,
            child: Container(
              padding: const EdgeInsets.symmetric(horizontal: 9, vertical: 6),
              decoration: BoxDecoration(
                color: const Color(0xCC170A2A),
                borderRadius: BorderRadius.circular(20),
              ),
              child: Text(
                '♥ ' + match.toString() + '%',
                style: const TextStyle(color: Color(0xFFB44CFF), fontWeight: FontWeight.w900),
              ),
            ),
          ),
        ],
      ),
    );
  }
}
"""

s = re.sub(r'class HomeContent extends (?:StatelessWidget|StatefulWidget)\s*\{.*\Z', home + profile, s, count=1, flags=re.S)


# Keep the four navigation destinations available after replacing HomeContent.
s += r"""
 
class Discover extends StatelessWidget {
  const Discover({super.key});
  @override
  Widget build(BuildContext context) => const _ZynoraSimplePage(
    title: 'Découvrir', subtitle: 'Découvre de nouveaux profils sur Zynora.',
    icon: Icons.explore_rounded,
  );
}

class Messages extends StatelessWidget {
  const Messages({super.key});
  @override
  Widget build(BuildContext context) => const _ZynoraSimplePage(
    title: 'Messages', subtitle: 'Tes conversations apparaîtront ici.',
    icon: Icons.chat_bubble_outline_rounded,
  );
}

class Likes extends StatelessWidget {
  const Likes({super.key});
  @override
  Widget build(BuildContext context) => const _ZynoraSimplePage(
    title: 'Likes', subtitle: 'Retrouve ici les personnes qui te plaisent.',
    icon: Icons.favorite_border_rounded,
  );
}

class Profile extends StatelessWidget {
  const Profile({super.key});
  @override
  Widget build(BuildContext context) => const _ZynoraSimplePage(
    title: 'Mon profil', subtitle: 'Ton espace personnel Zynora.',
    icon: Icons.person_outline_rounded,
  );
}

class _ZynoraSimplePage extends StatelessWidget {
  final String title;
  final String subtitle;
  final IconData icon;
  const _ZynoraSimplePage({required this.title, required this.subtitle, required this.icon});

  @override
  Widget build(BuildContext context) => ListView(
    padding: const EdgeInsets.all(20),
    children: [
      const SizedBox(height: 28),
      Icon(icon, size: 54, color: const Color(0xFFB44CFF)),
      const SizedBox(height: 16),
      Text(title, textAlign: TextAlign.center,
        style: const TextStyle(fontSize: 24, fontWeight: FontWeight.w900)),
      const SizedBox(height: 8),
      Text(subtitle, textAlign: TextAlign.center,
        style: const TextStyle(color: Colors.white70)),
    ],
  );
}
"""

if 'class _HomeContentState' not in s or 'Mini-jeux à deux' not in s or 'Horoscope quotidien' not in s:
    raise SystemExit('Feature injection failed')

# Normalize multiline Dart labels and horoscope copy before formatting.
s = re.sub(
    r"const Text\('Trouvez votre\s+moitié sur Z'",
    "const Text('Trouvez votre moitié sur Z'",
    s,
)
s = re.sub(
    r"content: const Text\(\s*'Amour 💕 :.*?style: TextStyle\(height: 1\.5\),",
    """content: const Text(
          '''Amour 💕 : une belle énergie pour communiquer et te rapprocher des personnes importantes.

Travail / études 📚 : avance étape par étape, tu seras plus efficace en restant concentré.

Argent 💰 : évite les dépenses impulsives aujourd’hui.

Chance ✨ : 8/10

Conseil 💜 : fais confiance à ton intuition, mais prends le temps de réfléchir.''',
          style: const TextStyle(height: 1.5),""",
    s,
    count=1,
    flags=re.S,
)

# Shared toast helper for authentication pages and other top-level widgets.
if not re.search(r"(?m)^void _toast\\(BuildContext context, String message\\)", s):
    s += r"""

void _toast(BuildContext context, String message) {
  ScaffoldMessenger.of(context).showSnackBar(
    SnackBar(content: Text(message), behavior: SnackBarBehavior.floating),
  );
}
"""

p.write_text(s, encoding="utf-8")
