import React from 'react';
import { View, Text, StyleSheet, TouchableOpacity, ScrollView } from 'react-native';
import { Ionicons } from '@expo/vector-icons';
import { Colors, Spacing, FontSizes, BorderRadius, Shadows } from '../../src/core/theme';

interface MenuItemProps {
  icon: keyof typeof Ionicons.glyphMap;
  label: string;
  onPress?: () => void;
  showBadge?: boolean;
  badgeCount?: number;
}

const MenuItem: React.FC<MenuItemProps> = ({ icon, label, onPress, showBadge, badgeCount }) => (
  <TouchableOpacity style={styles.menuItem} onPress={onPress} activeOpacity={0.7}>
    <View style={styles.menuIconContainer}>
      <Ionicons name={icon} size={22} color={Colors.primary} />
    </View>
    <Text style={styles.menuText}>{label}</Text>
    {showBadge && badgeCount && badgeCount > 0 && (
      <View style={styles.badge}>
        <Text style={styles.badgeText}>{badgeCount}</Text>
      </View>
    )}
    <Ionicons name="chevron-forward" size={20} color={Colors.gray[400]} />
  </TouchableOpacity>
);

interface StatItemProps {
  value: string | number;
  label: string;
}

const StatItem: React.FC<StatItemProps> = ({ value, label }) => (
  <View style={styles.statItem}>
    <Text style={styles.statNumber}>{value}</Text>
    <Text style={styles.statLabel}>{label}</Text>
  </View>
);

export default function ProfileScreen() {
  return (
    <ScrollView style={styles.container} showsVerticalScrollIndicator={false}>
      {/* Profile Header */}
      <View style={styles.header}>
        <View style={styles.avatar}>
          <Ionicons name="person" size={50} color={Colors.primary} />
        </View>
        <Text style={styles.name}>Öğrenci Adı</Text>
        <Text style={styles.email}>ogrenci@akdeniz.edu.tr</Text>
        <View style={styles.departmentBadge}>
          <Text style={styles.departmentText}>Bilgisayar Mühendisliği</Text>
        </View>
      </View>

      {/* Stats */}
      <View style={styles.statsContainer}>
        <StatItem value={42} label="Soru" />
        <View style={styles.divider} />
        <StatItem value={128} label="Mesaj" />
        <View style={styles.divider} />
        <StatItem value={15} label="Gün" />
      </View>

      {/* Menu Sections */}
      <View style={styles.section}>
        <Text style={styles.sectionTitle}>Aktivite</Text>
        <View style={styles.menuContainer}>
          <MenuItem icon="bookmark-outline" label="Kaydedilenler" badgeCount={5} showBadge />
          <MenuItem icon="time-outline" label="Sohbet Geçmişi" />
          <MenuItem icon="star-outline" label="Değerlendirmelerim" />
        </View>
      </View>

      <View style={styles.section}>
        <Text style={styles.sectionTitle}>Hesap</Text>
        <View style={styles.menuContainer}>
          <MenuItem icon="person-outline" label="Profili Düzenle" />
          <MenuItem icon="notifications-outline" label="Bildirimler" />
          <MenuItem icon="shield-outline" label="Gizlilik" />
        </View>
      </View>

      <View style={styles.section}>
        <Text style={styles.sectionTitle}>Destek</Text>
        <View style={styles.menuContainer}>
          <MenuItem icon="help-circle-outline" label="Yardım Merkezi" />
          <MenuItem icon="chatbubble-outline" label="Geri Bildirim" />
          <MenuItem icon="document-text-outline" label="Kullanım Koşulları" />
        </View>
      </View>

      {/* Logout Button */}
      <TouchableOpacity style={styles.logoutButton} activeOpacity={0.7}>
        <Ionicons name="log-out-outline" size={22} color={Colors.error} />
        <Text style={styles.logoutText}>Çıkış Yap</Text>
      </TouchableOpacity>

      <View style={styles.footer}>
        <Text style={styles.versionText}>CSE Chatbot v1.0.0</Text>
      </View>
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: Colors.background,
  },
  header: {
    alignItems: 'center',
    paddingVertical: Spacing.xxl,
    backgroundColor: Colors.white,
  },
  avatar: {
    width: 100,
    height: 100,
    borderRadius: BorderRadius.full,
    backgroundColor: `${Colors.primary}15`,
    justifyContent: 'center',
    alignItems: 'center',
    marginBottom: Spacing.lg,
  },
  name: {
    fontSize: FontSizes.xxl,
    fontWeight: '600',
    color: Colors.black,
    marginBottom: Spacing.xs,
  },
  email: {
    fontSize: FontSizes.md,
    color: Colors.gray[500],
    marginBottom: Spacing.sm,
  },
  departmentBadge: {
    backgroundColor: Colors.gray[100],
    paddingHorizontal: Spacing.md,
    paddingVertical: Spacing.xs,
    borderRadius: BorderRadius.full,
  },
  departmentText: {
    fontSize: FontSizes.sm,
    color: Colors.gray[600],
    fontWeight: '500',
  },
  statsContainer: {
    flexDirection: 'row',
    backgroundColor: Colors.white,
    marginTop: Spacing.lg,
    paddingVertical: Spacing.xl,
    justifyContent: 'space-around',
  },
  statItem: {
    alignItems: 'center',
    flex: 1,
  },
  statNumber: {
    fontSize: FontSizes.xxl,
    fontWeight: '700',
    color: Colors.primary,
  },
  statLabel: {
    fontSize: FontSizes.sm,
    color: Colors.gray[500],
    marginTop: Spacing.xs,
  },
  divider: {
    width: 1,
    backgroundColor: Colors.gray[200],
  },
  section: {
    marginTop: Spacing.lg,
  },
  sectionTitle: {
    fontSize: FontSizes.sm,
    fontWeight: '600',
    color: Colors.gray[500],
    textTransform: 'uppercase',
    marginLeft: Spacing.lg,
    marginBottom: Spacing.sm,
  },
  menuContainer: {
    backgroundColor: Colors.white,
  },
  menuItem: {
    flexDirection: 'row',
    alignItems: 'center',
    paddingHorizontal: Spacing.lg,
    paddingVertical: Spacing.md,
    borderBottomWidth: 1,
    borderBottomColor: Colors.gray[100],
  },
  menuIconContainer: {
    width: 32,
    height: 32,
    borderRadius: BorderRadius.sm,
    backgroundColor: `${Colors.primary}10`,
    justifyContent: 'center',
    alignItems: 'center',
  },
  menuText: {
    flex: 1,
    fontSize: FontSizes.lg,
    color: Colors.black,
    marginLeft: Spacing.md,
  },
  badge: {
    backgroundColor: Colors.error,
    borderRadius: BorderRadius.full,
    minWidth: 20,
    height: 20,
    justifyContent: 'center',
    alignItems: 'center',
    marginRight: Spacing.sm,
  },
  badgeText: {
    color: Colors.white,
    fontSize: FontSizes.xs,
    fontWeight: '600',
  },
  logoutButton: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'center',
    backgroundColor: Colors.white,
    marginTop: Spacing.lg,
    paddingVertical: Spacing.lg,
    gap: Spacing.sm,
  },
  logoutText: {
    fontSize: FontSizes.lg,
    color: Colors.error,
    fontWeight: '500',
  },
  footer: {
    alignItems: 'center',
    paddingVertical: Spacing.xxl,
  },
  versionText: {
    fontSize: FontSizes.sm,
    color: Colors.gray[400],
  },
});
