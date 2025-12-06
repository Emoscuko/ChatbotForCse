import React from 'react';
import { View, Text, StyleSheet, TouchableOpacity } from 'react-native';
import { Ionicons } from '@expo/vector-icons';
import { IFeedItem } from '../types';
import { Colors, Spacing, BorderRadius, FontSizes, Shadows } from '../core/theme';
import { getRelativeTime } from '../utils/date';

interface FeedCardProps {
  item: IFeedItem;
  onPress?: (item: IFeedItem) => void;
}

const getIconName = (type: IFeedItem['type']): keyof typeof Ionicons.glyphMap => {
  switch (type) {
    case 'menu':
      return 'restaurant';
    case 'event':
      return 'calendar';
    case 'announcement':
      return 'megaphone';
    default:
      return 'newspaper';
  }
};

const getIconColor = (type: IFeedItem['type']): string => {
  switch (type) {
    case 'menu':
      return Colors.success;
    case 'event':
      return Colors.accent;
    case 'announcement':
      return Colors.error;
    default:
      return Colors.primary;
  }
};

export const FeedCard: React.FC<FeedCardProps> = ({ item, onPress }) => {
  const iconName = getIconName(item.type);
  const iconColor = getIconColor(item.type);

  return (
    <TouchableOpacity
      style={styles.card}
      onPress={() => onPress?.(item)}
      activeOpacity={0.7}
    >
      <View style={[styles.iconContainer, { backgroundColor: `${iconColor}20` }]}>
        <Ionicons name={iconName} size={24} color={iconColor} />
      </View>
      <View style={styles.content}>
        <Text style={styles.title} numberOfLines={2}>
          {item.title}
        </Text>
        <Text style={styles.summary} numberOfLines={2}>
          {item.summary}
        </Text>
        <View style={styles.footer}>
          <Text style={styles.date}>{getRelativeTime(item.date)}</Text>
          <View style={styles.typeTag}>
            <Text style={[styles.typeText, { color: iconColor }]}>
              {item.type === 'menu' ? 'Menü' :
               item.type === 'event' ? 'Etkinlik' :
               item.type === 'announcement' ? 'Duyuru' : 'Haber'}
            </Text>
          </View>
        </View>
      </View>
    </TouchableOpacity>
  );
};

const styles = StyleSheet.create({
  card: {
    flexDirection: 'row',
    backgroundColor: Colors.white,
    borderRadius: BorderRadius.lg,
    padding: Spacing.lg,
    marginBottom: Spacing.md,
    ...Shadows.md,
  },
  iconContainer: {
    width: 48,
    height: 48,
    borderRadius: BorderRadius.full,
    justifyContent: 'center',
    alignItems: 'center',
    marginRight: Spacing.md,
  },
  content: {
    flex: 1,
  },
  title: {
    fontSize: FontSizes.lg,
    fontWeight: '600',
    color: Colors.black,
    marginBottom: Spacing.xs,
  },
  summary: {
    fontSize: FontSizes.md,
    color: Colors.gray[600],
    marginBottom: Spacing.sm,
    lineHeight: 20,
  },
  footer: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
  },
  date: {
    fontSize: FontSizes.sm,
    color: Colors.gray[500],
  },
  typeTag: {
    paddingHorizontal: Spacing.sm,
    paddingVertical: Spacing.xs,
    borderRadius: BorderRadius.sm,
    backgroundColor: Colors.gray[100],
  },
  typeText: {
    fontSize: FontSizes.xs,
    fontWeight: '500',
  },
});

export default FeedCard;
