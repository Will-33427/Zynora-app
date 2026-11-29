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
      if (value.isEmpty || !RegExp(r'^[^@\\s]+@[^@\\s]+\\.[^@\\s]+
print("Supabase patch completed.")
).hasMatch(value)) {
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
        content: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            const Text('Entre le code reçu par SMS puis ton nouveau mot de passe.'),
            const SizedBox(height: 12),
            TextField(controller: otpController, keyboardType: TextInputType.number, decoration: const InputDecoration(labelText: 'Code SMS')),
            const SizedBox(height: 8),
            TextField(controller: newPasswordController, obscureText: true, decoration: const InputDecoration(labelText: 'Nouveau mot de passe')),
          ],
        ),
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

  Future<void> _showPhoneOtpConfirmation(String phone) async {
    final otpController = TextEditingController();
    await showDialog<void>(
      context: context,
      barrierDismissible: false,
      builder: (dialogContext) => AlertDialog(
        title: const Text('Confirmer ton numéro'),
        content: Column(mainAxisSize: MainAxisSize.min, children: [
          const Text('Entre le code reçu par SMS pour confirmer ton numéro.'),
          const SizedBox(height: 12),
          TextField(controller: otpController, keyboardType: TextInputType.number, decoration: const InputDecoration(labelText: 'Code SMS')),
        ]),
        actions: [
          TextButton(onPressed: () => Navigator.pop(dialogContext), child: const Text('Plus tard')),
          ElevatedButton(
            onPressed: () async {
              try {
                final result = await Supabase.instance.client.auth.verifyOTP(phone: phone, token: otpController.text.trim(), type: OtpType.sms);
                if (result.session != null && mounted) {
                  Navigator.of(context).pop();
                  Navigator.of(context).pushAndRemoveUntil(MaterialPageRoute(builder: (_) => const HomePage()), (route) => false);
                } else {
                  _toast(context, 'Code incorrect ou expiré.');
                }
              } on AuthException catch (e) {
                _toast(context, e.message);
              } catch (_) {
                _toast(context, 'Impossible de confirmer le numéro.');
              }
            },
            child: const Text('Confirmer'),
          ),
        ],
      ),
    );
    otpController.dispose();
  }
'''
p.write_text(s, encoding="utf-8")
print("Supabase patch completed.")
