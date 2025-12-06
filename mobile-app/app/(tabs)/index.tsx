import React, { useState, useRef, useEffect } from 'react';
import {
  View,
  FlatList,
  StyleSheet,
  KeyboardAvoidingView,
  Platform,
  ActivityIndicator,
} from 'react-native';
import { ChatBubble } from '../../src/components/ChatBubble';
import { InputBox } from '../../src/components/InputBox';
import { IMessage } from '../../src/types';
import { chatService } from '../../src/services/chatService';
import { Colors, Spacing } from '../../src/core/theme';

export default function ChatScreen() {
  const [messages, setMessages] = useState<IMessage[]>([
    {
      id: '1',
      text: 'Merhaba! Ben CSE Chatbot. Size nasıl yardımcı olabilirim?',
      sender: 'bot',
      timestamp: new Date(),
      status: 'sent',
    },
  ]);
  const [isLoading, setIsLoading] = useState(false);
  const flatListRef = useRef<FlatList>(null);

  const scrollToBottom = () => {
    setTimeout(() => {
      flatListRef.current?.scrollToEnd({ animated: true });
    }, 100);
  };

  const handleSend = async (text: string) => {
    // Create user message
    const userMessage = chatService.createMessage(text, 'user');
    setMessages((prev) => [...prev, userMessage]);
    scrollToBottom();

    setIsLoading(true);

    try {
      // Try to get response from API
      const response = await chatService.sendMessage(text);

      if (response) {
        const botMessage = chatService.createMessage(response.message, 'bot');
        setMessages((prev) => [...prev, botMessage]);
      } else {
        // Fallback to simulated response if API fails
        setTimeout(() => {
          const botMessage = chatService.createMessage(
            getSimulatedResponse(text),
            'bot'
          );
          setMessages((prev) => [...prev, botMessage]);
        }, 500);
      }
    } catch (error) {
      // Simulated response for demo
      setTimeout(() => {
        const botMessage = chatService.createMessage(
          getSimulatedResponse(text),
          'bot'
        );
        setMessages((prev) => [...prev, botMessage]);
      }, 500);
    } finally {
      setIsLoading(false);
      scrollToBottom();
    }
  };

  // Simulated responses for demo purposes
  const getSimulatedResponse = (query: string): string => {
    const lowerQuery = query.toLowerCase();

    if (lowerQuery.includes('yemek') || lowerQuery.includes('menü')) {
      return '🍽️ Bugünün menüsü:\n\n• Çorba: Mercimek\n• Ana Yemek: Tavuk Sote\n• Yan Yemek: Pilav\n• Salata: Mevsim Salata\n• Tatlı: Sütlaç';
    }

    if (lowerQuery.includes('kütüphane')) {
      return '📚 Kütüphane Çalışma Saatleri:\n\nHafta içi: 08:00 - 22:00\nHafta sonu: 09:00 - 18:00\n\nFinal döneminde 7/24 açık!';
    }

    if (lowerQuery.includes('final') || lowerQuery.includes('sınav')) {
      return '📝 Final sınavları 13-24 Ocak 2025 tarihleri arasında yapılacaktır.\n\nDetaylı program için öğrenci bilgi sistemini kontrol edebilirsiniz.';
    }

    if (lowerQuery.includes('staj')) {
      return '💼 Staj başvuruları:\n\n• Yaz stajı için son başvuru: 15 Mayıs\n• Zorunlu staj süresi: 40 iş günü\n• Başvuru: Bölüm sekreterliği';
    }

    if (lowerQuery.includes('merhaba') || lowerQuery.includes('selam')) {
      return 'Merhaba! 👋 Size nasıl yardımcı olabilirim?\n\nBana şunları sorabilirsiniz:\n• Yemek menüsü\n• Kütüphane saatleri\n• Final programı\n• Staj başvuruları';
    }

    return 'Sorunuzu anladım. Şu an backend bağlantısı olmadan çalışıyorum.\n\nBana yemek menüsü, kütüphane saatleri, final programı veya staj başvuruları hakkında sorular sorabilirsiniz.';
  };

  const renderMessage = ({ item }: { item: IMessage }) => (
    <ChatBubble message={item} showTimestamp />
  );

  return (
    <KeyboardAvoidingView
      style={styles.container}
      behavior={Platform.OS === 'ios' ? 'padding' : 'height'}
      keyboardVerticalOffset={90}
    >
      <FlatList
        ref={flatListRef}
        data={messages}
        keyExtractor={(item) => item.id}
        renderItem={renderMessage}
        style={styles.messageList}
        contentContainerStyle={styles.messageListContent}
        showsVerticalScrollIndicator={false}
      />

      {isLoading && (
        <View style={styles.loadingContainer}>
          <ActivityIndicator size="small" color={Colors.primary} />
        </View>
      )}

      <InputBox onSend={handleSend} disabled={isLoading} />
    </KeyboardAvoidingView>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: Colors.background,
  },
  messageList: {
    flex: 1,
  },
  messageListContent: {
    padding: Spacing.lg,
    paddingBottom: Spacing.xl,
  },
  loadingContainer: {
    padding: Spacing.sm,
    alignItems: 'flex-start',
    paddingLeft: Spacing.lg,
  },
});
