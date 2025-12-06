import React, { useState, useEffect, useCallback } from 'react';
import { FlatList, StyleSheet, RefreshControl, View, Text } from 'react-native';
import { FeedCard } from '../../src/components/FeedCard';
import { IFeedItem } from '../../src/types';
import { feedService } from '../../src/services/feedService';
import { Colors, Spacing, FontSizes } from '../../src/core/theme';

export default function FeedScreen() {
  const [feedItems, setFeedItems] = useState<IFeedItem[]>([]);
  const [refreshing, setRefreshing] = useState(false);
  const [loading, setLoading] = useState(true);

  const loadFeed = useCallback(async () => {
    try {
      const items = await feedService.getFeed();
      setFeedItems(items);
    } catch (error) {
      console.error('Failed to load feed:', error);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadFeed();
  }, [loadFeed]);

  const onRefresh = async () => {
    setRefreshing(true);
    await loadFeed();
    setRefreshing(false);
  };

  const handleCardPress = (item: IFeedItem) => {
    // Navigate to detail or open link
    console.log('Pressed:', item.title);
  };

  const renderItem = ({ item }: { item: IFeedItem }) => (
    <FeedCard item={item} onPress={handleCardPress} />
  );

  const renderEmptyList = () => (
    <View style={styles.emptyContainer}>
      <Text style={styles.emptyText}>Henüz içerik yok</Text>
      <Text style={styles.emptySubtext}>Aşağı çekerek yenileyin</Text>
    </View>
  );

  return (
    <FlatList
      data={feedItems}
      keyExtractor={(item) => item.id}
      renderItem={renderItem}
      style={styles.container}
      contentContainerStyle={[
        styles.listContent,
        feedItems.length === 0 && styles.emptyListContent,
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
