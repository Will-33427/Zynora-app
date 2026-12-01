from pathlib import Path
import re

p = Path("lib/main.dart")
s = p.read_text(encoding="utf-8")

home = r"""class HomeContent extends StatelessWidget {
  const HomeContent({super.key});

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
            border: Border.all(color: Color(0x59B44CFF)),
          ),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              const Text(
                'Trouvez votre\\nmoitié sur Z',
                style: TextStyle(fontSize: 26, fontWeight: FontWeight.w900),
              ),
              const SizedBox(height: 8),
              const Text(
                'Des connexions qui vous ressemblent.',
                style: TextStyle(color: Colors.white70),
              ),
              const SizedBox(height: 18),
              FilledButton(
                onPressed: () => _toast(context, 'Découvrir les profils'),
                child: const Text('Commencer →'),
              ),
            ],
          ),
        ),
        const SizedBox(height: 20),
        const Text(
          'Profils pour vous',
          style: TextStyle(fontSize: 20, fontWeight: FontWeight.w900),
        ),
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

  const MiniProfile({
    super.key,
    required this.name,
    required this.age,
    required this.match,
  });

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
        border: Border.all(color: Color(0x59B44CFF)),
      ),
      child: Stack(
        children: [
          const Center(
            child: Icon(Icons.person, size: 75, color: Colors.white30),
          ),
          Positioned(
            top: 10,
            right: 10,
            child: CircleAvatar(
              radius: 15,
              backgroundColor: Color(0xFFB44CFF),
              child: const Icon(Icons.check, size: 17),
            ),
          ),
          Positioned(
            left: 12,
            bottom: 12,
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  '$name 💕',
                  style: const TextStyle(
                    fontWeight: FontWeight.w900,
                    fontSize: 17,
                  ),
                ),
                Text(
                  '$age ans • Kinshasa',
                  style: const TextStyle(color: Colors.white60),
                ),
              ],
            ),
          ),
          Positioned(
            right: 10,
            bottom: 12,
            child: Container(
              padding: const EdgeInsets.symmetric(horizontal: 9, vertical: 6),
              decoration: BoxDecoration(
                color: Color(0xCC170A2A),
                borderRadius: BorderRadius.circular(20),
              ),
              child: Text(
                '♥ $match%',
                style: const TextStyle(
                  color: Color(0xFFB44CFF),
                  fontWeight: FontWeight.w900,
                ),
              ),
            ),
          ),
        ],
      ),
    );
  }
}
"""

s = re.sub(
    r'class HomeContent extends StatelessWidget\s*\{.*?\nclass MiniProfile extends StatelessWidget\s*\{.*?\n\}',
    home + profile,
    s,
    count=1,
    flags=re.S,
)

if 'class HomeContent extends StatelessWidget' not in s or 'class MiniProfile extends StatelessWidget' not in s:
    raise SystemExit('Widget replacement failed')

s = s.replace('Colors.white54', 'Colors.white54')
p.write_text(s, encoding='utf-8')
