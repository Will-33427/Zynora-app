from pathlib import Path
import re

p = Path('lib/main.dart')
s = p.read_text(encoding='utf-8')

if "package:supabase_flutter/supabase_flutter.dart" not in s:
    s = s.replace("import 'package:flutter/material.dart';", "import 'package:flutter/material.dart';\nimport 'package:supabase_flutter/supabase_flutter.dart';", 1)

if 'Supabase.initialize(' not in s:
    pattern = r"void main\(\)\s*(?:async\s*)?\{.*?runApp\("
    repl = """void main() async {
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
              'Configuration Zynora manquante. Ajoute SUPABASE_URL et SUPABASE_ANON_KEY.',
              textAlign: TextAlign.center,
            ),
          ),
        ),
      ),
    ));
    return;
  }
  await Supabase.initialize(url: supabaseUrl, anonKey: supabaseAnonKey);
  runApp("""
    s, n = re.subn(pattern, repl, s, count=1, flags=re.S)
    if n == 0:
        raise SystemExit('main() insertion failed')

enter_pattern = r"Future<void>\s+enter\(\)\s+async\s*\{.*?\n\s*\}"
enter_repl = """Future<void> enter() async {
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
      final response = isEmailMode
          ? await Supabase.instance.client.auth.signInWithPassword(
              email: value,
              password: password,
            )
          : await Supabase.instance.client.auth.signInWithPassword(
              phone: value,
              password: password,
            );

      if (response.session == null) {
        _toast(context, 'Connexion non confirmée. Vérifie ton compte.');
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
  }"""
s, n = re.subn(enter_pattern, enter_repl, s, count=1, flags=re.S)
if n == 0:
    raise SystemExit('enter() replacement failed')

if 'Future<void> createAccount()' not in s:
    marker = 'Future<void> enter() async {'
    idx = s.find(marker)
    if idx == -1:
        raise SystemExit('enter marker not found')
    helper = """Future<void> createAccount() async {
    final value = _identifierController.text.trim();
    final password = _passwordController.text;
    if (value.isEmpty || password.length < 6) {
      _toast(context, 'Entre un identifiant et un mot de passe de 6 caractères minimum.');
      return;
    }
    setState(() => loading = true);
    try {
      final response = isEmailMode
          ? await Supabase.instance.client.auth.signUp(
              email: value,
              password: password,
            )
          : await Supabase.instance.client.auth.signUp(
              phone: value,
              password: password,
            );

      if (!mounted) return;
      if (response.session != null) {
        Navigator.of(context).pushAndRemoveUntil(
          MaterialPageRoute(builder: (_) => const HomePage()),
          (route) => false,
        );
      } else {
        _toast(context, isEmailMode
            ? 'Compte créé. Vérifie ton email pour confirmer.'
            : 'Compte créé. Confirme le code SMS envoyé.');
      }
    } on AuthException catch (e) {
      _toast(context, e.message);
    } catch (_) {
      _toast(context, 'Création du compte impossible.');
    } finally {
      if (mounted) setState(() => loading = false);
    }
  }

"""
    s = s[:idx] + helper + s[idx:]

s = s.replace("onPressed: () => _toast(context, 'Création de compte bientôt disponible.')", 'onPressed: createAccount')
s = s.replace('onPressed: () => _toast(context, "Création de compte bientôt disponible.")', 'onPressed: createAccount')

if 'currentSession' not in s and 'home: const LoginPage(),' in s:
    s = s.replace(
        'home: const LoginPage(),',
        'home: Supabase.instance.client.auth.currentSession == null ? const LoginPage() : const HomePage(),',
        1,
    )

p.write_text(s, encoding='utf-8')
print('Supabase authentication patch applied.')
