import React from 'react';
import { View, Text, StyleSheet } from 'react-native';
import { IMessage } from '../types';
import { Colors, Spacing, BorderRadius, FontSizes, Shadows } from '../core/theme';
import { getRelativeTime } from '../utils/date';

interface ChatBubbleProps {
  message: IMessage;
  showTimestamp?: boolean;
}

export const ChatBubble: React.FC<ChatBubbleProps> = ({ message, showTimestamp = true }) => {
  const isUser = message.sender === 'user';

  return (
    <View style={[styles.container, isUser ? styles.userContainer : styles.botContainer]}>
      <View style={[styles.bubble, isUser ? styles.userBubble : styles.botBubble]}>
        <Text style={[styles.text, isUser ? styles.userText : styles.botText]}>
          {message.text}
        </Text>
      </View>
      {showTimestamp && (
        <Text style={[styles.timestamp, isUser ? styles.userTimestamp : styles.botTimestamp]}>
          {getRelativeTime(message.timestamp)}
        </Text>
      )}
    </View>
  );
};

const styles = StyleSheet.create({
  container: {
    marginVertical: Spacing.xs,
    maxWidth: '80%',
  },
  userContainer: {
    alignSelf: 'flex-end',
    alignItems: 'flex-end',
  },
  botContainer: {
    alignSelf: 'flex-start',
    alignItems: 'flex-start',
  },
  bubble: {
    padding: Spacing.md,
    borderRadius: BorderRadius.xl,
  },
  userBubble: {
    backgroundColor: Colors.userBubble,
    borderBottomRightRadius: Spacing.xs,
  },
  botBubble: {
    backgroundColor: Colors.botBubble,
    borderBottomLeftRadius: Spacing.xs,
    ...Shadows.sm,
  },
  text: {
    fontSize: FontSizes.lg,
    lineHeight: 22,
  },
  userText: {
    color: Colors.userText,
  },
  botText: {
    color: Colors.botText,
  },
  timestamp: {
    fontSize: FontSizes.xs,
    marginTop: Spacing.xs,
  },
  userTimestamp: {
    color: Colors.gray[500],
  },
  botTimestamp: {
    color: Colors.gray[500],
  },
});

export default ChatBubble;
