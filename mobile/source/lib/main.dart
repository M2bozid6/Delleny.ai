import 'package:flutter/material.dart';

import 'screens/chat_screen.dart';

void main() {
  WidgetsFlutterBinding.ensureInitialized();
  runApp(const DeltaAiApp());
}

class DeltaAiApp extends StatelessWidget {
  const DeltaAiApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      debugShowCheckedModeBanner: false,
      title: 'Delta AI Assistant',
      theme: ThemeData(
        useMaterial3: true,
        brightness: Brightness.dark,
        scaffoldBackgroundColor: const Color(0xFF0F172A),
        colorScheme: const ColorScheme.dark(
          primary: Color(0xFF2563EB),
          secondary: Color(0xFF60A5FA),
          surface: Color(0xFF111827),
        ),
      ),
      home: const Directionality(
        textDirection: TextDirection.rtl,
        child: ChatScreen(),
      ),
    );
  }
}
