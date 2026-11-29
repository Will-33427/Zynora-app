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

if "Supabase.initialize(" not in s:
    m = re.search(r"void main\(\)\s*\{", s)
    if m:
        s = s[:m.start()] + """Future<void> main() async {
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
  await Supabase.initialize(url: supabaseUrl, anonKey: supabaseAnonKey);
""" + s[m.end():]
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
        _toast(context, isEmailMode
            ? 'Compte créé. Vérifie ton email.'
            : 'Compte créé. Confirme le code SMS.');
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

s = s.replace("Création de compte bientôt disponible.", "Compte créé avec succès.")
s = s.replace("onPressed: () => _toast(context, 'Compte créé avec succès.')", "onPressed: createAccount")
s = s.replace('onPressed: () => _toast(context, "Compte créé avec succès.")', 'onPressed: createAccount')

if "auth.currentSession" not in s:
    s = s.replace(
        "home: const LoginPage(),",
        "home: Supabase.instance.client.auth.currentSession == null ? const LoginPage() : const HomePage(),",
        1,
    )

p.write_text(s, encoding="utf-8")
print("Supabase patch completed.")
