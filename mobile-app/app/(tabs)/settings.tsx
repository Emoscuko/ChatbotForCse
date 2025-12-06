import React, { useState } from 'react';
import { View, Text, StyleSheet, Switch, TouchableOpacity, ScrollView, Alert } from 'react-native';
import { Ionicons } from '@expo/vector-icons';
import { Colors, Spacing, FontSizes, BorderRadius } from '../../src/core/theme';
import { Config } from '../../src/core/config';

interface SettingItemProps {
  icon: keyof typeof Ionicons.glyphMap;
  label: string;
  onPress?: () => void;
  value?: string;
  showArrow?: boolean;
  danger?: boolean;
  rightElement?: React.ReactNode;
}

const SettingItem: React.FC<SettingItemProps> = ({
  icon,
  label,
  onPress,
  value,
  showArrow = true,
  danger = false,
  rightElement,
}) => (
  <TouchableOpacity
    style={styles.settingItem}
    onPress={onPress}
    activeOpacity={onPress ? 0.7 : 1}
    disabled={!onPress && !rightElement}
  >
    <View style={styles.settingInfo}>
      <View style={[styles.iconContainer, danger && styles.dangerIconContainer]}>
        <Ionicons name={icon} size={20} color={danger ? Colors.error : Colors.primary} />
      </View>
      <Text style={[styles.settingText, danger && styles.dangerText]}>{label}</Text>
    </View>
    {rightElement ? (
      rightElement
    ) : (
      <View style={styles.settingValue}>
        {value && <Text style={styles.valueText}>{value}</Text>}
        {showArrow && onPress && (
          <Ionicons name="chevron-forward" size={20} color={Colors.gray[400]} />
        )}
      </View>
    )}
  </TouchableOpacity>
);

export default function SettingsScreen() {
  const [notifications, setNotifications] = useState(true);
  const [darkMode, setDarkMode] = useState(false);
  const [autoPlay, setAutoPlay] = useState(true);

  const handleClearCache = () => {
    Alert.alert(
      'Önbelleği Temizle',
      'Tüm önbellek verileri silinecek. Devam etmek istiyor musunuz?',
      [
        { text: 'İptal', style: 'cancel' },
        {
          text: 'Temizle',
          style: 'destructive',
          onPress: () => {
            // Clear cache logic here
            Alert.alert('Başarılı', 'Önbellek temizlendi.');
          },
        },
      ]
    );
  };

  const handleLanguageChange = () => {
    Alert.alert('Dil Seçimi', 'Şu an sadece Türkçe desteklenmektedir.');
  };

  return (
    <ScrollView style={styles.container} showsVerticalScrollIndicator={false}>
      {/* Preferences */}
      <View style={styles.section}>
        <Text style={styles.sectionTitle}>Tercihler</Text>
        <View style={styles.sectionContent}>
          <SettingItem
            icon="notifications-outline"
            label="Bildirimler"
            showArrow={false}
            rightElement={
              <Switch
                value={notifications}
                onValueChange={setNotifications}
                trackColor={{ false: Colors.gray[200], true: Colors.success }}
                thumbColor={Colors.white}
              />
            }
          />
          <SettingItem
            icon="moon-outline"
            label="Karanlık Mod"
            showArrow={false}
            rightElement={
              <Switch
                value={darkMode}
                onValueChange={setDarkMode}
                trackColor={{ false: Colors.gray[200], true: Colors.success }}
                thumbColor={Colors.white}
              />
            }
          />
          <SettingItem
            icon="play-circle-outline"
            label="Otomatik Oynat"
            showArrow={false}
            rightElement={
              <Switch
                value={autoPlay}
                onValueChange={setAutoPlay}
                trackColor={{ false: Colors.gray[200], true: Colors.success }}
                thumbColor={Colors.white}
              />
            }
          />
        </View>
      </View>

      {/* App Settings */}
      <View style={styles.section}>
        <Text style={styles.sectionTitle}>Uygulama</Text>
        <View style={styles.sectionContent}>
          <SettingItem
            icon="language-outline"
            label="Dil"
            value="Türkçe"
            onPress={handleLanguageChange}
          />
          <SettingItem
            icon="text-outline"
            label="Yazı Boyutu"
            value="Normal"
            onPress={() => {}}
          />
          <SettingItem
            icon="color-palette-outline"
            label="Tema Rengi"
            value="Mavi"
            onPress={() => {}}
          />
        </View>
      </View>

      {/* Data */}
      <View style={styles.section}>
        <Text style={styles.sectionTitle}>Veri</Text>
        <View style={styles.sectionContent}>
          <SettingItem
            icon="cloud-download-outline"
            label="Çevrimdışı Veri"
            value="25 MB"
            onPress={() => {}}
          />
          <SettingItem
            icon="trash-outline"
            label="Önbelleği Temizle"
            danger
            onPress={handleClearCache}
          />
        </View>
      </View>

      {/* About */}
      <View style={styles.section}>
        <Text style={styles.sectionTitle}>Hakkında</Text>
        <View style={styles.sectionContent}>
          <SettingItem
            icon="information-circle-outline"
            label="Versiyon"
            value={Config.APP_VERSION}
            showArrow={false}
          />
          <SettingItem
            icon="document-text-outline"
            label="Gizlilik Politikası"
            onPress={() => {}}
          />
          <SettingItem
            icon="shield-checkmark-outline"
            label="Kullanım Koşulları"
            onPress={() => {}}
          />
          <SettingItem
            icon="code-slash-outline"
            label="Açık Kaynak Lisansları"
            onPress={() => {}}
          />
        </View>
      </View>

      {/* Footer */}
      <View style={styles.footer}>
        <Text style={styles.footerText}>CSE Chatbot</Text>
        <Text style={styles.footerSubtext}>Akdeniz Üniversitesi</Text>
        <Text style={styles.footerVersion}>v{Config.APP_VERSION}</Text>
      </View>
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: Colors.background,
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
  sectionContent: {
    backgroundColor: Colors.white,
  },
  settingItem: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
    backgroundColor: Colors.white,
    paddingHorizontal: Spacing.lg,
    paddingVertical: Spacing.md,
    borderBottomWidth: 1,
    borderBottomColor: Colors.gray[100],
  },
  settingInfo: {
    flexDirection: 'row',
    alignItems: 'center',
    flex: 1,
  },
  iconContainer: {
    width: 32,
    height: 32,
    borderRadius: BorderRadius.sm,
    backgroundColor: `${Colors.primary}10`,
    justifyContent: 'center',
    alignItems: 'center',
  },
  dangerIconContainer: {
    backgroundColor: `${Colors.error}10`,
  },
  settingText: {
    fontSize: FontSizes.lg,
    color: Colors.black,
    marginLeft: Spacing.md,
  },
  dangerText: {
    color: Colors.error,
  },
  settingValue: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: Spacing.xs,
  },
  valueText: {
    fontSize: FontSizes.lg,
    color: Colors.gray[500],
  },
  footer: {
    alignItems: 'center',
    paddingVertical: Spacing.xxxl,
  },
  footerText: {
    fontSize: FontSizes.lg,
    fontWeight: '600',
    color: Colors.gray[600],
  },
  footerSubtext: {
    fontSize: FontSizes.md,
    color: Colors.gray[500],
    marginTop: Spacing.xs,
  },
  footerVersion: {
    fontSize: FontSizes.sm,
    color: Colors.gray[400],
    marginTop: Spacing.sm,
  },
});
