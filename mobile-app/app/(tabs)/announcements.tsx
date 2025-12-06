import React, { useState, useEffect, useCallback } from 'react';
import { FlatList, StyleSheet, RefreshControl, View, Text } from 'react-native';
import { NewsCard } from '../../src/components/NewsCard';
import { IAnnouncement } from '../../src/types';
import { feedService } from '../../src/services/feedService';
import { Colors, Spacing, FontSizes } from '../../src/core/theme';

export default function AnnouncementsScreen() {
  const [announcements, setAnnouncements] = useState<IAnnouncement[]>([]);
  const [refreshing, setRefreshing] = useState(false);
  const [loading, setLoading] = useState(true);

  const loadAnnouncements = useCallback(async () => {
    try {
      const items = await feedService.getAnnouncements();
      setAnnouncements(items);
    } catch (error) {
      console.error('Failed to load announcements:', error);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadAnnouncements();
  }, [loadAnnouncements]);

  const onRefresh = async () => {
    setRefreshing(true);
    await loadAnnouncements();
    setRefreshing(false);
  };

  const handleCardPress = (announcement: IAnnouncement) => {
    // Navigate to detail or open link
    console.log('Pressed:', announcement.title);
  };

  const renderItem = ({ item }: { item: IAnnouncement }) => (
    <NewsCard announcement={item} onPress={handleCardPress} />
  );

  const renderEmptyList = () => (
    <View style={styles.emptyContainer}>
      <Text style={styles.emptyText}>Henüz duyuru yok</Text>
      <Text style={styles.emptySubtext}>Aşağı çekerek yenileyin</Text>
    </View>
  );

  return (
    <FlatList
      data={announcements}
      keyExtractor={(item) => item.id}
      renderItem={renderItem}
      style={styles.container}
      contentContainerStyle={[
        styles.listContent,
        announcements.length === 0 && styles.emptyListContent,
      ]}
      refreshControl={
        <RefreshControl
          refreshing={refreshing}
          onRefresh={onRefresh}
          colors={[Colors.primary]}
          tintColor={Colors.primary}
        />
      }
      ListEmptyComponent={!loading ? renderEmptyList : null}
      showsVerticalScrollIndicator={false}
    />
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: Colors.background,
  },
  listContent: {
    padding: Spacing.lg,
  },
  emptyListContent: {
    flex: 1,
    justifyContent: 'center',
  },
  emptyContainer: {
    alignItems: 'center',
    justifyContent: 'center',
    padding: Spacing.xxl,
  },
  emptyText: {
    fontSize: FontSizes.lg,
    fontWeight: '600',
    color: Colors.gray[600],
    marginBottom: Spacing.sm,
  },
  emptySubtext: {
    fontSize: FontSizes.md,
    color: Colors.gray[500],
  },
});
