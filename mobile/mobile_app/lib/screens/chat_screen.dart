import 'package:flutter/material.dart';

import '../models/chat_message.dart';
import '../services/api_service.dart';
import '../widgets/chat_input_bar.dart';
import '../widgets/message_bubble.dart';

class ChatScreen extends StatefulWidget {
  const ChatScreen({super.key});

  @override
  State<ChatScreen> createState() => _ChatScreenState();
}

class _ChatScreenState extends State<ChatScreen> {
  final TextEditingController _controller = TextEditingController();
  final ScrollController _scrollController = ScrollController();
  final List<ChatMessage> _messages = <ChatMessage>[
    ChatMessage(
      text: 'أهلًا بيك. اسألني عن الكلية.',
      sender: MessageSender.assistant,
      timestamp: DateTime.now(),
    ),
  ];
  bool _isLoading = false;

  @override
  void dispose() {
    _controller.dispose();
    _scrollController.dispose();
    super.dispose();
  }

  Future<void> _sendMessage() async {
    final text = _controller.text.trim();
    if (text.isEmpty || _isLoading) return;

    setState(() {
      _messages.add(
        ChatMessage(
            text: text, sender: MessageSender.user, timestamp: DateTime.now()),
      );
      _isLoading = true;
    });
    _controller.clear();
    _scrollToBottom();

    try {
      final answer = await ApiService.ask(text);
      if (!mounted) return;
      setState(() {
        _messages.add(
          ChatMessage(
            text: answer,
            sender: MessageSender.assistant,
            timestamp: DateTime.now(),
          ),
        );
      });
    } catch (_) {
      if (!mounted) return;
      setState(() {
        _messages.add(
          ChatMessage(
            text: 'تعذر الاتصال بالسيرفر. تأكد أن الباك إند يعمل بشكل صحيح وأن عنوانه صحيح.',
            sender: MessageSender.assistant,
            timestamp: DateTime.now(),
          ),
        );
      });
    } finally {
      if (!mounted) return;
      setState(() {
        _isLoading = false;
      });
      _scrollToBottom();
    }
  }

  void _scrollToBottom() {
    WidgetsBinding.instance.addPostFrameCallback((_) {
      if (!_scrollController.hasClients) return;
      _scrollController.animateTo(
        _scrollController.position.maxScrollExtent + 120,
        duration: const Duration(milliseconds: 250),
        curve: Curves.easeOut,
      );
    });
  }

  void _clearChat() {
    setState(() {
      _messages
        ..clear()
        ..add(
          ChatMessage(
            text: 'تم بدء محادثة جديدة. اسأل أي سؤال عن الكلية.',
            sender: MessageSender.assistant,
            timestamp: DateTime.now(),
          ),
        );
    });
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: const Color(0xFF000000),
      appBar: AppBar(
        backgroundColor: const Color(0xFF000000),
        surfaceTintColor: Colors.transparent,
        title: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
            Text('Delleny', style: TextStyle(color: Color(0xFF4A90E2), fontWeight: FontWeight.bold)),
        SizedBox(height: 2),
        Text(
          'DU AI College Chatbot',
          style: TextStyle(fontSize: 12, color: Colors.white70),),],
        ),
        actions: [
          IconButton(
            tooltip: 'محادثة جديدة',
            onPressed: _isLoading ? null : _clearChat,
            icon: const Icon(Icons.add_comment_outlined), color: Color(0xFF4A90E2)
          ),
        ],
      ),
      body: Column(
        children: [
          Expanded(
            child: ListView.builder(
              controller: _scrollController,
              padding: const EdgeInsets.symmetric(vertical: 14),
              itemCount: _messages.length + (_isLoading ? 1 : 0),
              itemBuilder: (context, index) {
                if (_isLoading && index == _messages.length) {
                  return const Align(
                    alignment: Alignment.centerLeft,
                    child: Padding(
                      padding: EdgeInsets.symmetric(
                          horizontal: 18, vertical: 10),
                      child: Text(
                        'جاري التفكير...',
                        style: TextStyle(color: Colors.white70),
                      ),
                    ),
                  );
                }
                return MessageBubble(message: _messages[index]);
              },
            ),
          ),
          ChatInputBar(
            controller: _controller,
            isLoading: _isLoading,
            onSend: _sendMessage,
          ),
        ],
      ),
    );
  }
}
