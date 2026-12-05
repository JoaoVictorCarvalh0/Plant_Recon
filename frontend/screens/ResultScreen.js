import { useEffect, useRef, useState } from "react";
import {
  View,
  Text,
  Image,
  ScrollView,
  StyleSheet,
  TouchableOpacity,
  ActivityIndicator,
  Alert,
  Platform,
} from "react-native";
import axios from "axios";
import { API_BASE_URL } from "../config";
import DiseaseCard from "../components/DiseaseCard";
import { saveAnalysis } from "../services/historyService";

export default function ResultScreen({ route, navigation }) {
  const { imageUri } = route.params;
  const [confirmed, setConfirmed] = useState(false);
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState(null);
  const mountedRef = useRef(true);
  const cancelRef = useRef(null);

  useEffect(() => {
    mountedRef.current = true;
    return () => {
      mountedRef.current = false;
      cancelRef.current?.();
    };
  }, []);

  useEffect(() => {
    if (confirmed) analyzeImage();
  }, [confirmed]);

  async function analyzeImage() {
    setLoading(true);
    setError(null);

    const source = axios.CancelToken.source();
    cancelRef.current = () => source.cancel("unmounted");

    try {
      const filename = imageUri.split("/").pop() || "plant.jpg";
      const ext = filename.split(".").pop()?.toLowerCase() || "jpg";
      const mimeType = ext === "png" ? "image/png" : "image/jpeg";

      const formData = new FormData();

      if (Platform.OS === "web") {
        const res = await fetch(imageUri);
        const blob = await res.blob();
        formData.append("image", new File([blob], filename, { type: mimeType }));

        const response = await axios.post(`${API_BASE_URL}/api/analyze`, formData, {
          cancelToken: source.token,
          timeout: 30000,
        });
        if (!mountedRef.current) return;
        setResult(response.data);
        saveAnalysis({ imageUri, species: response.data.species, health: response.data.health }).catch(() => {});
      } else {
        formData.append("image", { uri: imageUri, name: filename, type: mimeType });

        const response = await axios.post(`${API_BASE_URL}/api/analyze`, formData, {
          headers: { "Content-Type": "multipart/form-data" },
          cancelToken: source.token,
          timeout: 30000,
        });
        if (!mountedRef.current) return;
        setResult(response.data);
        saveAnalysis({ imageUri, species: response.data.species, health: response.data.health }).catch(() => {});
      }
    } catch (e) {
      if (axios.isCancel(e)) return;
      if (!mountedRef.current) return;
      let message;
      if (e?.code === "ECONNABORTED") {
        message = "O servidor demorou demais para responder. Tente novamente.";
      } else if (!e?.response) {
        message = "Sem conexão com o servidor. Verifique a internet e se o servidor está ligado.";
      } else if (typeof e.response.data?.detail === "string") {
        message = e.response.data.detail;
      } else {
        message = `Erro no servidor (código ${e.response.status}). Tente novamente.`;
      }
      setError(message);
    } finally {
      if (mountedRef.current) setLoading(false);
    }
  }

  if (!confirmed) {
    return (
      <View style={styles.confirmContainer}>
        <Image source={{ uri: imageUri }} style={styles.confirmImage} resizeMode="cover" />
        <View style={styles.confirmCard}>
          <Text style={styles.confirmTitle}>Enviar para análise?</Text>
          <Text style={styles.confirmSub}>
            A imagem será enviada para identificação de espécie e diagnóstico de saúde.
          </Text>
          <TouchableOpacity style={styles.confirmBtn} onPress={() => setConfirmed(true)}>
            <Text style={styles.confirmBtnText}>🔬 Analisar agora</Text>
          </TouchableOpacity>
          <TouchableOpacity style={styles.cancelBtn} onPress={() => navigation.goBack()}>
            <Text style={styles.cancelBtnText}>Escolher outra foto</Text>
          </TouchableOpacity>
        </View>
      </View>
    );
  }

  if (loading) {
    return (
      <View style={styles.centered}>
        <ActivityIndicator size="large" color="#1a7a4a" />
        <Text style={styles.loadingText}>Analisando planta…</Text>
        <Text style={styles.loadingSubtext}>
          Consultando PlantNet e Kindwise
        </Text>
      </View>
    );
  }

  if (error) {
    return (
      <View style={styles.centered}>
        <Text style={styles.errorIcon}>⚠️</Text>
        <Text style={styles.errorTitle}>Erro na análise</Text>
        <Text style={styles.errorText}>{error}</Text>
        <TouchableOpacity style={styles.retryBtn} onPress={analyzeImage}>
          <Text style={styles.retryText}>Tentar novamente</Text>
        </TouchableOpacity>
        <TouchableOpacity
          style={styles.backBtn}
          onPress={() => navigation.goBack()}
        >
          <Text style={styles.backText}>Voltar</Text>
        </TouchableOpacity>
      </View>
    );
  }

  const species = result?.species || {};
  const health = result?.health || {};

  return (
    <ScrollView style={styles.container} contentContainerStyle={styles.content}>
      {/* Imagem analisada */}
      <Image source={{ uri: imageUri }} style={styles.plantImage} resizeMode="cover" />

      {/* === ESPÉCIE === */}
      <View style={styles.card}>
        <Text style={styles.cardTitle}>🌱 Identificação da Espécie</Text>

        {species.identified ? (
          <>
            <Text style={styles.speciesName}>{species.scientific_name}</Text>
            {species.common_names?.length > 0 && (
              <Text style={styles.commonName}>
                {species.common_names.slice(0, 3).join(" · ")}
              </Text>
            )}
            <View style={styles.row}>
              <Chip label={`Família: ${species.family}`} />
              <Chip label={`Gênero: ${species.genus}`} />
            </View>
            <ConfidenceBar value={species.confidence} />

            {species.top_results?.length > 1 && (
              <View style={styles.altResults}>
                <Text style={styles.altTitle}>Outras possibilidades:</Text>
                {species.top_results.slice(1).map((r, i) => (
                  <Text key={i} style={styles.altItem}>
                    • {r.scientific_name}{" "}
                    <Text style={styles.altConf}>({r.confidence}%)</Text>
                  </Text>
                ))}
              </View>
            )}
          </>
        ) : (
          <Text style={styles.notFound}>
            {species.error || "Pimenta não identificada"}
          </Text>
        )}
      </View>

      {/* === SAÚDE / DOENÇAS === */}
      <View style={styles.card}>
        <Text style={styles.cardTitle}>🔬 Diagnóstico de Saúde</Text>

        {health.is_healthy === null ? (
          <Text style={styles.notFound}>
            {health.error || "Diagnóstico indisponível"}
          </Text>
        ) : (
          <>
            <View
              style={[
                styles.healthBadge,
                health.is_healthy ? styles.healthy : styles.unhealthy,
              ]}
            >
              <Text style={styles.healthBadgeText}>
                {health.is_healthy
                  ? `✅ Planta saudável (${health.healthy_probability}%)`
                  : `⚠️ Problemas detectados (saúde: ${health.healthy_probability}%)`}
              </Text>
            </View>

            {!health.is_healthy && health.diseases?.length > 0 && (
              <View style={styles.diseasesList}>
                {health.diseases.map((disease, i) => (
                  <DiseaseCard key={i} disease={disease} />
                ))}
              </View>
            )}
          </>
        )}
      </View>

      {/* Ações */}
      <TouchableOpacity
        style={styles.newAnalysisBtn}
        onPress={() => navigation.navigate("Home")}
      >
        <Text style={styles.newAnalysisText}>Nova Análise</Text>
      </TouchableOpacity>
    </ScrollView>
  );
}

function Chip({ label }) {
  return (
    <View style={styles.chip}>
      <Text style={styles.chipText}>{label}</Text>
    </View>
  );
}

function ConfidenceBar({ value }) {
  const pct = Math.min(Math.max(value, 0), 100);
  const color = pct >= 70 ? "#1a7a4a" : pct >= 40 ? "#e6a817" : "#d9534f";
  return (
    <View style={styles.confContainer}>
      <Text style={styles.confLabel}>Confiança: {pct}%</Text>
      <View style={styles.confTrack}>
        <View style={[styles.confFill, { width: `${pct}%`, backgroundColor: color }]} />
      </View>
    </View>
  );
}

const styles = StyleSheet.create({
  confirmContainer: { flex: 1, backgroundColor: "#f0f7f4" },
  confirmImage: { width: "100%", height: "55%" },
  confirmCard: {
    flex: 1,
    backgroundColor: "#fff",
    borderTopLeftRadius: 28,
    borderTopRightRadius: 28,
    padding: 28,
    marginTop: -20,
    gap: 12,
    ...Platform.select({
      web: { boxShadow: "0px -2px 12px rgba(0,0,0,0.08)" },
      default: { elevation: 8, shadowColor: "#000", shadowOffset: { width: 0, height: -2 }, shadowOpacity: 0.08, shadowRadius: 8 },
    }),
  },
  confirmTitle: { fontSize: 22, fontWeight: "800", color: "#1a2e22", textAlign: "center" },
  confirmSub: { fontSize: 16, color: "#5a7a68", textAlign: "center", lineHeight: 22 },
  confirmBtn: {
    backgroundColor: "#1a7a4a",
    paddingVertical: 16,
    borderRadius: 16,
    alignItems: "center",
    marginTop: 8,
  },
  confirmBtnText: { color: "#fff", fontSize: 17, fontWeight: "700" },
  cancelBtn: { alignItems: "center", paddingVertical: 12 },
  cancelBtnText: { color: "#8aaa99", fontSize: 15 },
  container: { flex: 1, backgroundColor: "#f0f7f4" },
  content: { padding: 16, paddingBottom: 40 },
  centered: {
    flex: 1,
    justifyContent: "center",
    alignItems: "center",
    padding: 32,
    backgroundColor: "#f0f7f4",
  },
  plantImage: {
    width: "100%",
    height: 220,
    borderRadius: 16,
    marginBottom: 16,
  },
  card: {
    backgroundColor: "#fff",
    borderRadius: 16,
    padding: 20,
    marginBottom: 16,
    ...Platform.select({
      web: { boxShadow: "0px 1px 4px rgba(0,0,0,0.08)" },
      default: {
        shadowColor: "#000",
        shadowOffset: { width: 0, height: 1 },
        shadowOpacity: 0.08,
        shadowRadius: 4,
        elevation: 2,
      },
    }),
  },
  cardTitle: {
    fontSize: 17,
    fontWeight: "700",
    color: "#1a7a4a",
    marginBottom: 14,
  },
  speciesName: {
    fontSize: 22,
    fontWeight: "800",
    color: "#1a2e22",
    fontStyle: "italic",
    marginBottom: 4,
  },
  commonName: {
    fontSize: 15,
    color: "#5a7a68",
    marginBottom: 12,
  },
  row: {
    flexDirection: "row",
    flexWrap: "wrap",
    gap: 8,
    marginBottom: 12,
  },
  chip: {
    backgroundColor: "#e8f5ee",
    paddingHorizontal: 10,
    paddingVertical: 4,
    borderRadius: 20,
  },
  chipText: {
    fontSize: 14,
    color: "#1a7a4a",
    fontWeight: "600",
  },
  confContainer: { marginTop: 4 },
  confLabel: { fontSize: 15, color: "#5a7a68", marginBottom: 6 },
  confTrack: {
    height: 8,
    backgroundColor: "#e0ede7",
    borderRadius: 4,
    overflow: "hidden",
  },
  confFill: { height: 8, borderRadius: 4 },
  altResults: { marginTop: 14, borderTopWidth: 1, borderTopColor: "#e8f0ec", paddingTop: 12 },
  altTitle: { fontSize: 15, color: "#8aaa99", marginBottom: 6 },
  altItem: { fontSize: 16, color: "#3a5a4a", marginBottom: 3 },
  altConf: { color: "#8aaa99" },
  notFound: { fontSize: 15, color: "#8aaa99", fontStyle: "italic" },
  healthBadge: {
    padding: 14,
    borderRadius: 12,
    marginBottom: 12,
  },
  healthy: { backgroundColor: "#e8f5ee" },
  unhealthy: { backgroundColor: "#fff3e0" },
  healthBadgeText: { fontSize: 15, fontWeight: "700", color: "#1a2e22" },
  diseasesList: { gap: 10 },
  newAnalysisBtn: {
    backgroundColor: "#1a7a4a",
    paddingVertical: 18,
    borderRadius: 16,
    alignItems: "center",
    marginTop: 8,
  },
  newAnalysisText: { color: "#fff", fontSize: 17, fontWeight: "700" },
  loadingText: { marginTop: 20, fontSize: 18, fontWeight: "700", color: "#1a7a4a" },
  loadingSubtext: { marginTop: 8, fontSize: 16, color: "#8aaa99" },
  errorIcon: { fontSize: 48 },
  errorTitle: { fontSize: 20, fontWeight: "700", color: "#d9534f", marginTop: 12 },
  errorText: { fontSize: 16, color: "#5a7a68", textAlign: "center", marginTop: 8, marginBottom: 24 },
  retryBtn: {
    backgroundColor: "#1a7a4a",
    paddingHorizontal: 32,
    paddingVertical: 14,
    borderRadius: 12,
    marginBottom: 12,
  },
  retryText: { color: "#fff", fontWeight: "700", fontSize: 16 },
  backBtn: { paddingVertical: 10 },
  backText: { color: "#8aaa99", fontSize: 15 },
});
