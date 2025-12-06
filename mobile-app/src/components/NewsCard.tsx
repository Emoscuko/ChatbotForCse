import React from 'react';
import { View, Text, StyleSheet, TouchableOpacity, Image } from 'react-native';
import { Ionicons } from '@expo/vector-icons';
import { IAnnouncement } from '../types';
import { Colors, Spacing, BorderRadius, FontSizes, Shadows } from '../core/theme';
import { formatDate } from '../utils/date';

interface NewsCardProps {
  announcement: IAnnouncement;
  onPress?: (announcement: IAnnouncement) => void;
}

export const NewsCard: React.FC<NewsCardProps> = ({ announcement, onPress }) => {
  return (
    <TouchableOpacity
      style={styles.card}
      onPress={() => onPress?.(announcement)}
      activeOpacity={0.7}
    >
      <View style={styles.header}>
        {announcement.isImportant && (
          <View style={styles.importantBadge}>
            <Ionicons name="alert-circle" size={14} color={Colors.white} />
            <Text style={styles.importantText}>Önemli</Text>
          </View>
        )}
        {announcement.category && (
          <View style={styles.categoryBadge}>
            <Text style={styles.categoryText}>
              {announcement.category === 'academic' ? 'Akademik' :
               announcement.category === 'event' ? 'Etkinlik' : 'Genel'}
            </Text>
          </View>
        )}
      </View>

      <Text style={styles.title}>{announcement.title}</Text>
      <Text style={styles.content} numberOfLines={3}>
        {announcement.content}
      </Text>

      <View style={styles.footer}>
        <View style={styles.dateContainer}>
          <Ionicons name="calendar-outline" size={14} color={Colors.gray[500]} />
          <Text style={styles.date}>{formatDate(announcement.date)}</Text>
        </View>
        {announcement.author && (
          <View style={styles.authorContainer}>
            <Ionicons name="person-outline" size={14} color={Colors.gray[500]} />
            <Text style={styles.author}>{announcement.author}</Text>
          </View>
        )}
      </View>

      {announcement.link && (
        <View style={styles.linkContainer}>
          <Text style={styles.linkText}>Devamını oku</Text>
          <Ionicons name="arrow-forward" size={14} color={Colors.primary} />
        </View>
      )}
    </TouchableOpacity>
  );
};

const styles = StyleSheet.create({
  card: {
    backgroundColor: Colors.white,
    borderRadius: BorderRadius.lg,
    padding: Spacing.lg,
    marginBottom: Spacing.md,
    ...Shadows.md,
  },
  header: {
    flexDirection: 'row',
    marginBottom: Spacing.sm,
    flexWrap: 'wrap',
    gap: Spacing.xs,
  },
  importantBadge: {
    flexDirection: 'row',
    alignItems: 'center',
    backgroundColor: Colors.error,
    paddingHorizontal: Spacing.sm,
    paddingVertical: Spacing.xs,
    borderRadius: BorderRadius.sm,
    gap: Spacing.xs,
  },
  importantText: {
    color: Colors.white,
    fontSize: FontSizes.xs,
    fontWeight: '600',
  },
  categoryBadge: {
    backgroundColor: Colors.gray[100],
    paddingHorizontal: Spacing.sm,
    paddingVertical: Spacing.xs,
    borderRadius: BorderRadius.sm,
  },
  categoryText: {
    color: Colors.gray[600],
    fontSize: FontSizes.xs,
    fontWeight: '500',
  },
  title: {
    fontSize: FontSizes.xl,
    fontWeight: '600',
    color: Colors.black,
    marginBottom: Spacing.sm,
  },
  content: {
    fontSize: FontSizes.md,
    color: Colors.gray[600],
    lineHeight: 22,
    marginBottom: Spacing.md,
  },
  footer: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    paddingTop: Spacing.sm,
    borderTopWidth: 1,
    borderTopColor: Colors.gray[100],
  },
  dateContainer: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: Spacing.xs,
  },
  date: {
    fontSize: FontSizes.sm,
    color: Colors.gray[500],
  },
  authorContainer: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: Spacing.xs,
  },
  author: {
    fontSize: FontSizes.sm,
    color: Colors.gray[500],
  },
  linkContainer: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'flex-end',
    marginTop: Spacing.sm,
    gap: Spacing.xs,
  },
  linkText: {
    fontSize: FontSizes.sm,
    color: Colors.primary,
    fontWeight: '500',
  },
});

export default NewsCard;
