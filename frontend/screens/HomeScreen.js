import { useState, useCallback } from "react";
import {
  View,
  Text,
  TouchableOpacity,
  StyleSheet,
  Alert,
  Platform,
  ScrollView,
} from "react-native";
import * as ImagePicker from "expo-image-picker";
import { useFocusEffect } from "@react-navigation/native";
import { loadHistory } from "../services/historyService";

const TIPS = [
  "Fotografe folhas com sintomas visíveis para melhor diagnóstico.",
  "Luz natural melhora a precisão da identificação da espécie.",
  "Pimentas são suscetíveis a Bacterial Spot e Anthracnose.",
  "Mantenha distância de 20–40 cm para fotos mais nítidas.",
  "Fotografe a planta inteira para identificação de espécie.",
];

export default function HomeScreen({ navigation }) {
  const [scanCount, setScanCount] = useState(0);
  const tipIndex = new Date().getDate() % TIPS.length;

  useFocusEffect(
    useCallback(() => {
      loadHistory().then((h) => setScanCount(h.length));
    }, [])
  );

  async function pickFromGallery() {
    const permission = await ImagePicker.requestMediaLibraryPermissionsAsync();
    if (!permission.granted) {
      Alert.alert("Permissão necessária", "Permita o acesso à galeria nas configurações.");
      return;
    }
    const result = await ImagePicker.launchImageLibraryAsync({
      mediaTypes: ["images"],
      quality: 0.85,
    });
    if (!result.canceled && result.assets.length > 0) {
      navigation.push("Result", { imageUri: result.assets[0].uri });
    }
  }

  return (
    <ScrollView
      style={styles.scroll}
      contentContainerStyle={styles.container}
      showsVerticalScrollIndicator={false}
    >
      {/* ── Hero ── */}
      <View style={styles.hero}>
        <View style={styles.heroIconWrap}>
          <Text style={styles.heroIcon}>🌿</Text>
        </View>
        <Text style={styles.heroTitle}>Plant Recon</Text>
        <Text style={styles.heroSub}>
          Identifique espécies e diagnostique doenças em pimentas com IA
        </Text>
      </View>

      {/* ── Stat chip ── */}
      {scanCount > 0 && (
        <View style={styles.statRow}>
          <View style={styles.statChip}>
            <Text style={styles.statNum}>{scanCount}</Text>
            <Text style={styles.statLabel}>
              {scanCount === 1 ? "análise realizada" : "análises realizadas"}
            </Text>
          </View>
        </View>
      )}

      {/* ── Action cards ── */}
      <View style={styles.actions}>
        <TouchableOpacity
          style={[styles.actionCard, styles.cardPrimary]}
          onPress={() => navigation.navigate("Camera")}
          activeOpacity={0.88}
        >
          <View style={styles.actionIconWrap}>
            <Text style={styles.actionIcon}>📷</Text>
          </View>
          <View style={styles.actionText}>
            <Text style={styles.actionTitle}>Usar Câmera</Text>
            <Text style={styles.actionDesc}>Fotografe a planta agora</Text>
          </View>
          <Text style={styles.actionArrow}>›</Text>
        </TouchableOpacity>

        <TouchableOpacity
          style={[styles.actionCard, styles.cardSecondary]}
          onPress={pickFromGallery}
          activeOpacity={0.88}
        >
          <View style={[styles.actionIconWrap, styles.iconWrapLight]}>
            <Text style={styles.actionIcon}>🖼️</Text>
          </View>
          <View style={styles.actionText}>
            <Text style={[styles.actionTitle, styles.titleDark]}>Da Galeria</Text>
            <Text style={[styles.actionDesc, styles.descDark]}>Escolha uma foto salva</Text>
          </View>
          <Text style={[styles.actionArrow, styles.arrowDark]}>›</Text>
        </TouchableOpacity>
      </View>

      {/* ── Tip of the day ── */}
      <View style={styles.tipCard}>
        <Text style={styles.tipLabel}>💡 Dica</Text>
        <Text style={styles.tipText}>{TIPS[tipIndex]}</Text>
      </View>

      {/* ── Supported plants tag ── */}
      <View style={styles.tags}>
        <Text style={styles.tagsLabel}>Suporte atual:</Text>
        <View style={styles.tagRow}>
          <View style={styles.tag}>
            <Text style={styles.tagText}>🌶 Pimenta</Text>
          </View>
          <View style={[styles.tag, styles.tagFuture]}>
            <Text style={[styles.tagText, styles.tagTextFuture]}>🍅 Tomate · em breve</Text>
          </View>
        </View>
      </View>
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  scroll: { flex: 1, backgroundColor: "#f0f7f4" },
  container: { padding: 24, paddingBottom: 40 },

  // Hero
  hero: { alignItems: "center", marginTop: 8, marginBottom: 28 },
  heroIconWrap: {
    width: 96,
    height: 96,
    borderRadius: 48,
    backgroundColor: "#e8f5ee",
    justifyContent: "center",
    alignItems: "center",
    marginBottom: 16,
    ...Platform.select({
      web: { boxShadow: "0px 4px 16px rgba(26,122,74,0.15)" },
      default: { elevation: 4, shadowColor: "#1a7a4a", shadowOffset: { width: 0, height: 4 }, shadowOpacity: 0.15, shadowRadius: 8 },
    }),
  },
  heroIcon: { fontSize: 52 },
  heroTitle: { fontSize: 30, fontWeight: "800", color: "#1a7a4a", marginBottom: 8 },
  heroSub: {
    fontSize: 15,
    color: "#4a7a60",
    textAlign: "center",
    lineHeight: 22,
    paddingHorizontal: 16,
  },

  // Stat
  statRow: { alignItems: "center", marginBottom: 20 },
  statChip: {
    flexDirection: "row",
    alignItems: "center",
    backgroundColor: "#1a7a4a",
    paddingHorizontal: 16,
    paddingVertical: 8,
    borderRadius: 20,
    gap: 6,
  },
  statNum: { fontSize: 16, fontWeight: "800", color: "#fff" },
  statLabel: { fontSize: 13, color: "rgba(255,255,255,0.85)" },

  // Action cards
  actions: { gap: 14, marginBottom: 24 },
  actionCard: {
    flexDirection: "row",
    alignItems: "center",
    borderRadius: 18,
    padding: 18,
    gap: 14,
    ...Platform.select({
      web: { boxShadow: "0px 2px 8px rgba(0,0,0,0.1)" },
      default: { elevation: 3, shadowColor: "#000", shadowOffset: { width: 0, height: 2 }, shadowOpacity: 0.1, shadowRadius: 6 },
    }),
  },
  cardPrimary: { backgroundColor: "#1a7a4a" },
  cardSecondary: { backgroundColor: "#fff", borderWidth: 2, borderColor: "#e0ede7" },
  actionIconWrap: {
    width: 52,
    height: 52,
    borderRadius: 26,
    backgroundColor: "rgba(255,255,255,0.2)",
    justifyContent: "center",
    alignItems: "center",
  },
  iconWrapLight: { backgroundColor: "#e8f5ee" },
  actionIcon: { fontSize: 26 },
  actionText: { flex: 1 },
  actionTitle: { fontSize: 17, fontWeight: "700", color: "#fff" },
  titleDark: { color: "#1a2e22" },
  actionDesc: { fontSize: 13, color: "rgba(255,255,255,0.75)", marginTop: 2 },
  descDark: { color: "#6a9a7a" },
  actionArrow: { fontSize: 28, color: "rgba(255,255,255,0.6)", fontWeight: "300" },
  arrowDark: { color: "#c0d8c8" },

  // Tip
  tipCard: {
    backgroundColor: "#fffbeb",
    borderRadius: 14,
    padding: 16,
    borderLeftWidth: 4,
    borderLeftColor: "#f0c040",
    marginBottom: 24,
    gap: 6,
  },
  tipLabel: { fontSize: 13, fontWeight: "700", color: "#8a6a10" },
  tipText: { fontSize: 14, color: "#5a4a20", lineHeight: 20 },

  // Tags
  tags: { alignItems: "center", gap: 8 },
  tagsLabel: { fontSize: 12, color: "#9ab8a8", fontWeight: "600", textTransform: "uppercase", letterSpacing: 0.5 },
  tagRow: { flexDirection: "row", gap: 8, flexWrap: "wrap", justifyContent: "center" },
  tag: { backgroundColor: "#e8f5ee", paddingHorizontal: 12, paddingVertical: 6, borderRadius: 20 },
  tagText: { fontSize: 13, color: "#1a7a4a", fontWeight: "600" },
  tagFuture: { backgroundColor: "#f5f5f5", borderWidth: 1, borderColor: "#e0e0e0", borderStyle: "dashed" },
  tagTextFuture: { color: "#aaa", fontWeight: "500" },
});
