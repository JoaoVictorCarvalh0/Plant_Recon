import { useState, useCallback } from "react";
import {
  View,
  Text,
  FlatList,
  Image,
  TouchableOpacity,
  StyleSheet,
  Modal,
  ScrollView,
  Platform,
} from "react-native";
import { useFocusEffect } from "@react-navigation/native";
import { loadHistory, deleteEntry } from "../services/historyService";
import DiseaseCard from "../components/DiseaseCard";

export default function HistoryScreen() {
  const [history, setHistory] = useState([]);
  const [selected, setSelected] = useState(null);
  const [pendingDeleteId, setPendingDeleteId] = useState(null);

  useFocusEffect(
    useCallback(() => {
      loadHistory().then(setHistory);
    }, [])
  );

  async function confirmDelete(id) {
    try {
      await deleteEntry(id);
    } catch (_) {}
    setHistory((prev) => prev.filter((e) => e.id !== id));
    setPendingDeleteId(null);
    if (selected?.id === id) setSelected(null);
  }

  function formatDate(iso) {
    return new Date(iso).toLocaleDateString("pt-BR", {
      day: "2-digit",
      month: "short",
      year: "numeric",
      hour: "2-digit",
      minute: "2-digit",
    });
  }

  if (history.length === 0) {
    return (
      <View style={styles.empty}>
        <Text style={styles.emptyIcon}>🌱</Text>
        <Text style={styles.emptyTitle}>Nenhuma análise ainda</Text>
        <Text style={styles.emptyText}>
          As análises realizadas aparecerão aqui automaticamente
        </Text>
      </View>
    );
  }

  return (
    <>
      <FlatList
        data={history}
        keyExtractor={(item) => item.id}
        extraData={pendingDeleteId}
        contentContainerStyle={styles.list}
        renderItem={({ item }) => (
          <View style={styles.card}>
            <TouchableOpacity
              style={styles.cardTouch}
              onPress={() => setSelected(item)}
              activeOpacity={0.85}
            >
              <Image
                source={{ uri: item.imageUri }}
                style={styles.thumb}
                resizeMode="cover"
              />
              <View style={styles.cardBody}>
                <View style={styles.cardTop}>
                  <View
                    style={[
                      styles.healthDot,
                      item.health?.is_healthy === true
                        ? styles.dotGreen
                        : item.health?.is_healthy === false
                        ? styles.dotOrange
                        : styles.dotGray,
                    ]}
                  />
                  <Text style={styles.dateText}>{formatDate(item.date)}</Text>
                </View>
                <Text style={styles.cardSpecies} numberOfLines={1}>
                  {item.species?.scientific_name || "Espécie não identificada"}
                </Text>
                {item.species?.common_names?.[0] ? (
                  <Text style={styles.cardCommon} numberOfLines={1}>
                    {item.species.common_names[0]}
                  </Text>
                ) : null}
                <View
                  style={[
                    styles.badge,
                    item.health?.is_healthy === true
                      ? styles.badgeGreen
                      : item.health?.is_healthy === false
                      ? styles.badgeOrange
                      : styles.badgeGray,
                  ]}
                >
                  <Text style={styles.badgeText}>
                    {item.health?.is_healthy === true
                      ? "✅ Saudável"
                      : item.health?.is_healthy === false
                      ? `⚠️ ${item.health.diseases?.length ?? 1} doença(s)`
                      : "— Não diagnosticado"}
                  </Text>
                </View>
              </View>
            </TouchableOpacity>
            {pendingDeleteId === item.id ? (
              <View style={styles.deleteConfirm}>
                <TouchableOpacity style={styles.confirmYes} onPress={() => confirmDelete(item.id)}>
                  <Text style={styles.confirmYesText}>✓</Text>
                </TouchableOpacity>
                <TouchableOpacity style={styles.confirmNo} onPress={() => setPendingDeleteId(null)}>
                  <Text style={styles.confirmNoText}>✕</Text>
                </TouchableOpacity>
              </View>
            ) : (
              <TouchableOpacity
                onPress={() => setPendingDeleteId(item.id)}
                style={styles.trashBtn}
              >
                <Text style={styles.trashIcon}>🗑️</Text>
              </TouchableOpacity>
            )}
          </View>
        )}
      />

      {/* ── Detail Modal ── */}
      <Modal
        visible={!!selected}
        animationType="slide"
        presentationStyle={Platform.OS === "ios" ? "pageSheet" : "fullScreen"}
        onRequestClose={() => setSelected(null)}
      >
        {selected && (
          <View style={styles.modal}>
            <View style={styles.modalHeader}>
              <Text style={styles.modalTitle}>Detalhes</Text>
              <TouchableOpacity
                onPress={() => setSelected(null)}
                hitSlop={{ top: 8, bottom: 8, left: 8, right: 8 }}
              >
                <Text style={styles.closeBtn}>✕</Text>
              </TouchableOpacity>
            </View>

            <ScrollView contentContainerStyle={styles.modalContent}>
              <Image
                source={{ uri: selected.imageUri }}
                style={styles.modalImage}
                resizeMode="cover"
              />
              <Text style={styles.modalDate}>{formatDate(selected.date)}</Text>

              {/* Species */}
              <View style={styles.section}>
                <Text style={styles.sectionTitle}>🌱 Identificação da Espécie</Text>
                {selected.species?.identified ? (
                  <>
                    <Text style={styles.speciesName}>
                      {selected.species.scientific_name}
                    </Text>
                    {selected.species.common_names?.length > 0 && (
                      <Text style={styles.commonName}>
                        {selected.species.common_names.slice(0, 3).join(" · ")}
                      </Text>
                    )}
                    <Text style={styles.confText}>
                      Confiança: {selected.species.confidence}%
                    </Text>
                  </>
                ) : (
                  <Text style={styles.notFound}>Espécie não identificada</Text>
                )}
              </View>

              {/* Health */}
              <View style={styles.section}>
                <Text style={styles.sectionTitle}>🔬 Diagnóstico de Saúde</Text>
                {selected.health?.is_healthy != null ? (
                  <>
                    <View
                      style={[
                        styles.healthChip,
                        selected.health.is_healthy
                          ? styles.chipGreen
                          : styles.chipOrange,
                      ]}
                    >
                      <Text style={styles.chipText}>
                        {selected.health.is_healthy
                          ? `✅ Planta saudável (${selected.health.healthy_probability}%)`
                          : `⚠️ Problemas detectados (${selected.health.healthy_probability}%)`}
                      </Text>
                    </View>
                    {selected.health.diseases?.map((d, i) => (
                      <DiseaseCard key={i} disease={d} />
                    ))}
                  </>
                ) : (
                  <Text style={styles.notFound}>Diagnóstico indisponível</Text>
                )}
              </View>

              {pendingDeleteId === selected.id ? (
                <View style={styles.modalDeleteConfirm}>
                  <Text style={styles.modalDeleteQuestion}>Confirmar remoção?</Text>
                  <View style={styles.modalDeleteRow}>
                    <TouchableOpacity style={styles.modalConfirmYes} onPress={() => confirmDelete(selected.id)}>
                      <Text style={styles.confirmYesText}>Remover</Text>
                    </TouchableOpacity>
                    <TouchableOpacity style={styles.modalConfirmNo} onPress={() => setPendingDeleteId(null)}>
                      <Text style={styles.confirmNoText}>Cancelar</Text>
                    </TouchableOpacity>
                  </View>
                </View>
              ) : (
                <TouchableOpacity
                  style={styles.deleteBtn}
                  onPress={() => setPendingDeleteId(selected.id)}
                >
                  <Text style={styles.deleteBtnText}>🗑 Remover do histórico</Text>
                </TouchableOpacity>
              )}
            </ScrollView>
          </View>
        )}
      </Modal>
    </>
  );
}

const styles = StyleSheet.create({
  list: { padding: 16, gap: 14 },
  card: {
    flexDirection: "row",
    backgroundColor: "#fff",
    borderRadius: 18,
    overflow: "hidden",
    alignItems: "stretch",
    ...Platform.select({
      web: { boxShadow: "0px 2px 10px rgba(0,0,0,0.09)" },
      default: { elevation: 3, shadowColor: "#000", shadowOffset: { width: 0, height: 2 }, shadowOpacity: 0.09, shadowRadius: 6 },
    }),
  },
  cardTouch: { flex: 1, flexDirection: "row", alignItems: "center" },
  thumb: { width: 100, height: 100 },
  cardBody: { flex: 1, paddingHorizontal: 14, paddingVertical: 12, gap: 5, justifyContent: "center" },
  cardTop: { flexDirection: "row", alignItems: "center", gap: 6, marginBottom: 2 },
  healthDot: { width: 8, height: 8, borderRadius: 4 },
  dotGreen: { backgroundColor: "#1a7a4a" },
  dotOrange: { backgroundColor: "#e6a817" },
  dotGray: { backgroundColor: "#ccc" },
  cardSpecies: { fontSize: 16, fontWeight: "700", color: "#1a2e22", fontStyle: "italic" },
  cardCommon: { fontSize: 13, color: "#5a7a68" },
  badge: { alignSelf: "flex-start", paddingHorizontal: 10, paddingVertical: 4, borderRadius: 20, marginTop: 2 },
  badgeGreen: { backgroundColor: "#e8f5ee" },
  badgeOrange: { backgroundColor: "#fff3e0" },
  badgeGray: { backgroundColor: "#f0f0f0" },
  badgeText: { fontSize: 12, fontWeight: "600", color: "#3a5a4a" },
  dateText: { fontSize: 11, color: "#aaa" },
  trashBtn: {
    justifyContent: "center",
    alignItems: "center",
    paddingHorizontal: 16,
    borderLeftWidth: 1,
    borderLeftColor: "#f0f0f0",
    alignSelf: "stretch",
  },
  trashIcon: { fontSize: 20 },
  deleteConfirm: {
    flexDirection: "column",
    borderLeftWidth: 1,
    borderLeftColor: "#f0f0f0",
    alignSelf: "stretch",
  },
  confirmYes: {
    flex: 1,
    justifyContent: "center",
    alignItems: "center",
    backgroundColor: "#d9534f",
    paddingHorizontal: 14,
  },
  confirmNo: {
    flex: 1,
    justifyContent: "center",
    alignItems: "center",
    backgroundColor: "#f0f0f0",
    paddingHorizontal: 14,
  },
  confirmYesText: { color: "#fff", fontWeight: "700", fontSize: 15 },
  confirmNoText: { color: "#666", fontWeight: "600", fontSize: 15 },
  modalDeleteConfirm: { margin: 16, gap: 10 },
  modalDeleteQuestion: { fontSize: 15, fontWeight: "700", color: "#d9534f", textAlign: "center" },
  modalDeleteRow: { flexDirection: "row", gap: 10 },
  modalConfirmYes: {
    flex: 1, padding: 14, borderRadius: 12,
    backgroundColor: "#d9534f", alignItems: "center",
  },
  modalConfirmNo: {
    flex: 1, padding: 14, borderRadius: 12,
    backgroundColor: "#f0f0f0", alignItems: "center",
  },

  // Empty state
  empty: { flex: 1, justifyContent: "center", alignItems: "center", padding: 40, backgroundColor: "#f0f7f4" },
  emptyIcon: { fontSize: 64, marginBottom: 16 },
  emptyTitle: { fontSize: 20, fontWeight: "700", color: "#1a7a4a", marginBottom: 8 },
  emptyText: { fontSize: 14, color: "#8aaa99", textAlign: "center", lineHeight: 20 },

  // Modal
  modal: { flex: 1, backgroundColor: "#f0f7f4" },
  modalHeader: {
    flexDirection: "row",
    justifyContent: "space-between",
    alignItems: "center",
    padding: 20,
    paddingTop: 56,
    backgroundColor: "#1a7a4a",
  },
  modalTitle: { fontSize: 18, fontWeight: "700", color: "#fff" },
  closeBtn: { fontSize: 20, color: "#fff", fontWeight: "600" },
  modalContent: { padding: 16, paddingBottom: 40 },
  modalImage: { width: "100%", height: 220, borderRadius: 16, marginBottom: 8 },
  modalDate: { fontSize: 12, color: "#8aaa99", marginBottom: 16, textAlign: "center" },
  section: {
    backgroundColor: "#fff",
    borderRadius: 16,
    padding: 18,
    marginBottom: 14,
    gap: 8,
    ...Platform.select({
      web: { boxShadow: "0px 1px 4px rgba(0,0,0,0.08)" },
      default: { elevation: 2, shadowColor: "#000", shadowOffset: { width: 0, height: 1 }, shadowOpacity: 0.08, shadowRadius: 4 },
    }),
  },
  sectionTitle: { fontSize: 16, fontWeight: "700", color: "#1a7a4a", marginBottom: 4 },
  speciesName: { fontSize: 20, fontWeight: "800", color: "#1a2e22", fontStyle: "italic" },
  commonName: { fontSize: 14, color: "#5a7a68" },
  confText: { fontSize: 13, color: "#8aaa99" },
  notFound: { fontSize: 14, color: "#8aaa99", fontStyle: "italic" },
  healthChip: { padding: 12, borderRadius: 10, marginBottom: 8 },
  chipGreen: { backgroundColor: "#e8f5ee" },
  chipOrange: { backgroundColor: "#fff3e0" },
  chipText: { fontSize: 14, fontWeight: "700", color: "#1a2e22" },
  deleteBtn: {
    margin: 16,
    padding: 16,
    borderRadius: 14,
    backgroundColor: "#fff0f0",
    alignItems: "center",
    borderWidth: 1,
    borderColor: "#ffcccc",
  },
  deleteBtnText: { color: "#d9534f", fontWeight: "700", fontSize: 15 },
});
