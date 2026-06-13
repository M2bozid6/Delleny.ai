import 'dart:convert';

import 'package:http/http.dart' as http;

class ApiService {
  static const String baseUrl = String.fromEnvironment(
    'API_BASE_URL',
    defaultValue: 'http://10.0.2.2:8000',
  );

  static Future<String> ask(String question) async {
    final uri = Uri.parse('$baseUrl/ask');
    final response = await http
        .post(
          uri,
          headers: {'Content-Type': 'application/json'},
          body: jsonEncode({'question': question, 'top_k': 3}),
        )
        .timeout(const Duration(seconds: 25));

    if (response.statusCode != 200) {
      throw Exception('Server returned ${response.statusCode}');
    }

    final Map<String, dynamic> data = jsonDecode(response.body) as Map<String, dynamic>;
    final answer = data['answer'];
    if (answer is String && answer.trim().isNotEmpty) {
      return answer.trim();
    }
    throw Exception('Empty answer');
  }
}
