from pathlib import Path
import re

p = Path("lib/main.dart")
s = p.read_text(encoding="utf-8")

pubspec = Path("pubspec.yaml")
if pubspec.exists():
    y = pubspec.read_text(encoding="utf-8")
    if "supabase_flutter:" not in y:
        if "dependencies:\n" in y:
            y = y.replace("dependencies:\n", "dependencies:\n  supabase_flutter: ^2.9.1\n", 1)
        else:
            y += "\ndependencies:\n  supabase_flutter: ^2.9.1\n"
        pubspec.write_text(y, encoding="utf-8")
        print("Added supabase_flutter dependency.")

if "package:supabase_flutter/supabase_flutter.dart" not in s:
    imports = re.search(r"(import .*?;\n)+", s)
    if imports:
        s = s[:imports.end()] + "import 'package:supabase_flutter/supabase_flutter.dart';\n" + s[imports.end():]
    else:
        s = "import 'package:supabase_flutter/supabase_flutter.dart';\n" + s

# Safely replace the original Flutter main() function with an async Supabase-aware main().
if "Supabase.initialize(" not in s:
    main_match = re.search(r"void main\(\)\s*(?:=>\s*([^;]+);|\{)", s)
    if main_match:
        start = main_match.start()
        if main_match.group(1):
            body = "  " + main_match.group(1).strip() + ";"
            end = main_match.end()
        else:
            brace = s.find("{", main_match.start())
            depth = 0
            end = None
            for i in range(brace, len(s)):
                if s[i] == "{":
                    depth += 1
                elif s[i] == "}":
                    depth -= 1
                    if depth == 0:
                        end = i + 1
                        break
            if end is None:
                raise SystemExit("Could not safely locate the end of main(); refusing to patch.")
            body = s[brace + 1:end - 1].strip()

        new_main = """Future<void> main() async {
  WidgetsFlutterBinding.ensureInitialized();
  const supabaseUrl = String.fromEnvironment('SUPABASE_URL');
  const supabaseAnonKey = String.fromEnvironment('SUPABASE_ANON_KEY');

  if (supabaseUrl.isEmpty || supabaseAnonKey.isEmpty) {
    runApp(const MaterialApp(
      debugShowCheckedModeBanner: false,
      home: Scaffold(
        body: Center(
          child: Padding(
            padding: EdgeInsets.all(24),
            child: Text(
              'Configuration Supabase manquante.',
              textAlign: TextAlign.center,
            ),
          ),
        ),
      ),
    ));
    return;
  }

  await Supabase.initialize(
    url: supabaseUrl,
    anonKey: supabaseAnonKey,
  );

  BODY_PLACEHOLDER
}"""
        new_main = new_main.replace("BODY_PLACEHOLDER", body)
        s = s[:start] + new_main + s[end:]
    else:
        print("WARNING: main() not found; leaving startup unchanged.")

def replace_method(source, signature, replacement):
    start = source.find(signature)
    if start < 0:
        return source, False
    brace = source.find("{", start)
    if brace < 0:
        return source, False
    depth = 0
    for i in range(brace, len(source)):
        if source[i] == "{":
            depth += 1
        elif source[i] == "}":
            depth -= 1
            if depth == 0:
                return source[:start] + replacement + source[i+1:], True
    return source, False

enter = r'''Future<void> enter() async {
    final value = _identifierController.text.trim();
    final password = _passwordController.text;
    if (value.isEmpty || password.isEmpty) {
      _toast(context, 'Entre ton identifiant et ton mot de passe.');
      return;
    }
    if (isEmailMode && !RegExp(r'^[^@\s]+@[^@\s]+\.[^@\s]+$').hasMatch(value)) {
      _toast(context, 'Adresse email invalide.');
      return;
    }
    if (!isEmailMode && value.replaceAll(RegExp(r'[^0-9+]'), '').length < 8) {
      _toast(context, 'Numéro de téléphone invalide.');
      return;
    }
    setState(() => loading = true);
    try {
      final result = isEmailMode
          ? await Supabase.instance.client.auth.signInWithPassword(
              email: value, password: password)
          : await Supabase.instance.client.auth.signInWithPassword(
              phone: value, password: password);
      if (result.session == null) {
        _toast(context, 'Connexion non confirmée.');
        return;
      }
      if (!mounted) return;
      Navigator.of(context).pushAndRemoveUntil(
        MaterialPageRoute(builder: (_) => const HomePage()),
        (route) => false,
      );
    } on AuthException catch (e) {
      _toast(context, e.message);
    } catch (_) {
      _toast(context, 'Impossible de se connecter. Réessaie.');
    } finally {
      if (mounted) setState(() => loading = false);
    }
  }'''
s, ok = replace_method(s, "Future<void> enter() async", enter)
print("enter:", "patched" if ok else "not found")

create = r'''Future<void> createAccount() async {
    final value = _identifierController.text.trim();
    final password = _passwordController.text;
    if (value.isEmpty || password.length < 6) {
      _toast(context, 'Mot de passe: 6 caractères minimum.');
      return;
    }
    setState(() => loading = true);
    try {
      final result = isEmailMode
          ? await Supabase.instance.client.auth.signUp(
              email: value, password: password)
          : await Supabase.instance.client.auth.signUp(
              phone: value, password: password);
      if (!mounted) return;
      if (result.session != null) {
        Navigator.of(context).pushAndRemoveUntil(
          MaterialPageRoute(builder: (_) => const HomePage()),
          (route) => false,
        );
      } else {
        if (isEmailMode) {
          _toast(context, 'Compte créé. Vérifie ton email.');
        } else if (mounted) {
          await _showPhoneOtpConfirmation(value);
        }
      }
    } on AuthException catch (e) {
      _toast(context, e.message);
    } catch (_) {
      _toast(context, 'Création du compte impossible.');
    } finally {
      if (mounted) setState(() => loading = false);
    }
  }

'''
if "Future<void> createAccount() async" not in s:
    marker = "Future<void> enter() async"
    idx = s.find(marker)
    if idx >= 0:
        s = s[:idx] + create + s[idx:]
    else:
        print("WARNING: enter() not found; createAccount not inserted.")


# Ensure the login state owns the fields used by the authentication methods.
state_marker = "class _LoginPageState extends State<LoginPage> {"
if state_marker not in s:
    raise SystemExit("Login state class not found; refusing to apply an unsafe patch.")
state_fields = """class _LoginPageState extends State<LoginPage> {
  final TextEditingController _identifierController = TextEditingController();
  final TextEditingController _passwordController = TextEditingController();
  Future<void> _showPhoneOtpConfirmation(String phone) async {
    final otpController = TextEditingController();
    try {
      await showDialog<void>(
        context: context,
        builder: (dialogContext) => AlertDialog(
          title: const Text('Confirmer le numéro'),
          content: TextField(
            controller: otpController,
            keyboardType: TextInputType.number,
            decoration: const InputDecoration(labelText: 'Code reçu par SMS'),
          ),
          actions: [
            TextButton(
              onPressed: () => Navigator.pop(dialogContext),
              child: const Text('Annuler'),
            ),
            FilledButton(
              onPressed: () async {
                final token = otpController.text.trim();
                if (token.isEmpty) return;
                try {
                  await Supabase.instance.client.auth.verifyOTP(
                    phone: phone,
                    token: token,
                    type: OtpType.sms,
                  );
                  if (dialogContext.mounted) Navigator.pop(dialogContext);
                  if (!mounted) return;
                  Navigator.of(context).pushAndRemoveUntil(
                    MaterialPageRoute(builder: (_) => HomePage()),
                    (route) => false,
                  );
                } on AuthException catch (e) {
                  _toast(context, e.message);
                } catch (_) {
                  _toast(context, 'Code SMS invalide.');
                }
              },
              child: const Text('Confirmer'),
            ),
          ],
        ),
      );
    } finally {
      otpController.dispose();
    }
  }
"""
if "final TextEditingController _identifierController" not in s:
    s = s.replace(state_marker, state_fields, 1)

# Add missing login flags without duplicating fields already present in the original UI.
state_start = s.find(state_marker)
if state_start >= 0:
    state_end = s.find("\n}", state_start)
    state_body = s[state_start:state_end if state_end >= 0 else len(s)]
    missing = []
    if not re.search(r"\bbool\s+isEmailMode\b", state_body):
        missing.append("  bool isEmailMode = true;")
    if not re.search(r"\bbool\s+loading\b", state_body):
        missing.append("  bool loading = false;")
    if missing:
        insert_at = s.find("{", state_start) + 1
        s = s[:insert_at] + "\n" + "\n".join(missing) + s[insert_at:]

# Provide the missing HomePage as a wrapper around the existing HomeContent.
if not re.search(r"class\s+HomePage\s+extends\s+", s):
    s += """
class HomePage extends StatelessWidget {
  const HomePage({super.key});

  @override
  Widget build(BuildContext context) {
    return const Scaffold(body: HomeContent());
  }
}
"""

# Use the const constructor defined above.
s = re.sub(r"(?<!const )\bHomePage\(\)", "const HomePage()", s)

s = s.replace("Création de compte bientôt disponible.", "Compte créé avec succès.")
s = s.replace("onPressed: () => _toast(context, 'Compte créé avec succès.')", "onPressed: createAccount")
s = s.replace('onPressed: () => _toast(context, "Compte créé avec succès.")', 'onPressed: createAccount')

if "auth.currentSession" not in s:
    s = s.replace(
        "home: const LoginPage(),",
        "home: Supabase.instance.client.auth.currentSession == null ? const LoginPage() : const HomePage(),",
        1,
    )


# Password recovery and phone OTP confirmation.
forgot = r'''Future<void> forgotPassword() async {
    final value = _identifierController.text.trim();
    if (isEmailMode) {
      if (value.isEmpty || !RegExp(r'^[^@\s]+@[^@\s]+\.[^@\s]+$').hasMatch(value)) {
        _toast(context, 'Entre une adresse email valide.');
        return;
      }
      try {
        await Supabase.instance.client.auth.resetPasswordForEmail(value);
        _toast(context, 'Un lien de réinitialisation a été envoyé par email.');
      } on AuthException catch (e) {
        _toast(context, e.message);
      } catch (_) {
        _toast(context, 'Impossible d’envoyer le lien.');
      }
      return;
    }
    if (value.isEmpty || value.replaceAll(RegExp(r'[^0-9+]'), '').length < 8) {
      _toast(context, 'Entre un numéro de téléphone valide.');
      return;
    }
    try {
      await Supabase.instance.client.auth.signInWithOtp(phone: value, shouldCreateUser: false);
      if (!mounted) return;
      await _showPhonePasswordReset(value);
    } on AuthException catch (e) {
      _toast(context, e.message);
    } catch (_) {
      _toast(context, 'Impossible d’envoyer le code SMS.');
    }
  }

  Future<void> _showPhonePasswordReset(String phone) async {
    final otpController = TextEditingController();
    final newPasswordController = TextEditingController();
    await showDialog<void>(
      context: context,
      builder: (dialogContext) => AlertDialog(
        title: const Text('Réinitialiser le mot de passe'),
        content: Column(mainAxisSize: MainAxisSize.min, children: [
          const Text('Entre le code reçu par SMS puis ton nouveau mot de passe.'),
          const SizedBox(height: 12),
          TextField(controller: otpController, keyboardType: TextInputType.number, decoration: const InputDecoration(labelText: 'Code SMS')),
          const SizedBox(height: 8),
          TextField(controller: newPasswordController, obscureText: true, decoration: const InputDecoration(labelText: 'Nouveau mot de passe')),
        ]),
        actions: [
          TextButton(onPressed: () => Navigator.pop(dialogContext), child: const Text('Annuler')),
          ElevatedButton(
            onPressed: () async {
              final otp = otpController.text.trim();
              final newPassword = newPasswordController.text;
              if (otp.length < 4 || newPassword.length < 6) {
                _toast(context, 'Code invalide ou mot de passe trop court.');
                return;
              }
              try {
                await Supabase.instance.client.auth.verifyOTP(phone: phone, token: otp, type: OtpType.sms);
                await Supabase.instance.client.auth.updateUser(UserAttributes(password: newPassword));
                if (dialogContext.mounted) Navigator.pop(dialogContext);
                _toast(context, 'Mot de passe modifié avec succès.');
              } on AuthException catch (e) {
                _toast(context, e.message);
              } catch (_) {
                _toast(context, 'Impossible de modifier le mot de passe.');
              }
            },
            child: const Text('Valider'),
          ),
        ],
      ),
    );
    otpController.dispose();
    newPasswordController.dispose();
  }
'''

if "Future<void> forgotPassword() async" not in s:
    idx = s.find("Future<void> enter() async")
    if idx >= 0:
        s = s[:idx] + forgot + "\n" + s[idx:]

if "forgotPassword" in s and "Mot de passe oublié ?" not in s:
    start = s.find("class LoginPage")
    end = s.find("class HomePage", start if start >= 0 else 0)
    section = s[start:end] if start >= 0 and end >= 0 else ""
    pos = section.find("return Scaffold(")
    if pos >= 0:
        global_pos = start + pos + len("return Scaffold(")
        s = s[:global_pos] + "\n      floatingActionButton: TextButton(onPressed: forgotPassword, child: const Text('Mot de passe oublié ?')), " + s[global_pos:]

# Normalize every malformed password-recovery TextButton, including variants
# produced with line breaks or extra whitespace by the source ZIP.
password_button = re.compile(
    r"TextButton\\s*\\(\\s*child\\s*:\\s*const\\s+Text\\(\\s*(['\"])Mot de passe oublié \\?\\1\\s*\\)\\s*\\)",
    re.MULTILINE,
)
s, repaired_count = password_button.subn(
    "TextButton(onPressed: forgotPassword, child: const Text('Mot de passe oublié ?'))",
    s,
)
print("Malformed password-recovery buttons repaired:", repaired_count)

# Restrict the callback to the LoginPage. The video-call section must never
# contain a reference to forgotPassword.
login_start = s.find("class LoginPage")
login_end = s.find("class HomePage", login_start if login_start >= 0 else 0)
if login_start >= 0 and login_end >= 0:
    login_section = s[login_start:login_end]
    login_section = re.sub(
        r"TextButton\\s*\\(\\s*child\\s*:\\s*const\\s+Text\\(\\s*(['\"])Mot de passe oublié \\?\\1\\s*\\)\\s*\\)",
        "TextButton(onPressed: forgotPassword, child: const Text('Mot de passe oublié ?'))",
        login_section,
        flags=re.MULTILINE,
    )
    s = s[:login_start] + login_section + s[login_end:]

# Fail before Flutter compilation if the known malformed constructor survived.
if re.search(
    r"TextButton\\s*\\(\\s*child\\s*:\\s*const\\s+Text\\(\\s*(['\"])Mot de passe oublié \\?\\1",
    s,
    flags=re.MULTILINE,
):
    raise SystemExit("Malformed password-recovery TextButton remains after source generation.")

# Remove any stale password-recovery callback from the video-call page.
video_start = s.find("class ZynoraVideoCallPage")
if video_start >= 0:
    video_end = s.find("class ", video_start + len("class ZynoraVideoCallPage"))
    if video_end < 0:
        video_end = len(s)
    video_section = s[video_start:video_end]
    video_section = video_section.replace(
        "TextButton(child: const Text('Mot de passe oublié ?'))",
        ""
    )
    video_section = video_section.replace(
        "onPressed: forgotPassword,",
        ""
    )
    s = s[:video_start] + video_section + s[video_end:]

p.write_text(s, encoding="utf-8")
print("Supabase patch completed.")
