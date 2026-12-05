import { useState } from "react";
import { View, Text, TouchableOpacity, StyleSheet } from "react-native";

export default function DiseaseCard({ disease }) {
  const [expanded, setExpanded] = useState(false);

  const hasDetails =
    disease.description ||
    disease.cause ||
    disease.treatment?.biological?.length > 0 ||
    disease.treatment?.chemical?.length > 0 ||
    disease.treatment?.prevention?.length > 0;

  return (
    <View style={styles.card}>
      <TouchableOpacity
        style={styles.header}
        onPress={() => hasDetails && setExpanded(e => !e)}
        activeOpacity={hasDetails ? 0.7 : 1}
      >
        <View style={styles.headerLeft}>
          <Text style={styles.diseaseName}>{disease.local_name || disease.name}</Text>
          {disease.cause ? (
            <Text style={styles.cause}>Causa: {disease.cause}</Text>
          ) : null}
        </View>
        <View style={styles.headerRight}>
          <Text style={styles.probability}>{disease.probability}%</Text>
          {hasDetails && (
            <Text style={styles.chevron}>{expanded ? "▲" : "▼"}</Text>
          )}
        </View>
      </TouchableOpacity>

      {expanded && (
        <View style={styles.body}>
          {disease.description ? (
            <View style={styles.section}>
              <Text style={styles.sectionTitle}>Descrição</Text>
              <Text style={styles.sectionText}>{disease.description}</Text>
            </View>
          ) : null}

          <TreatmentList title="Tratamento Biológico" items={disease.treatment?.biological} />
          <TreatmentList title="Tratamento Químico" items={disease.treatment?.chemical} />
          <TreatmentList title="Prevenção" items={disease.treatment?.prevention} />
        </View>
      )}
    </View>
  );
}

function TreatmentList({ title, items }) {
  if (!items || items.length === 0) return null;
  return (
    <View style={styles.section}>
      <Text style={styles.sectionTitle}>{title}</Text>
      {items.map((item, i) => (
        <Text key={i} style={styles.bulletItem}>• {item}</Text>
      ))}
    </View>
  );
}

const styles = StyleSheet.create({
  card: {
    backgroundColor: "#fff8f0",
    borderRadius: 12,
    borderLeftWidth: 4,
    borderLeftColor: "#e6a817",
    overflow: "hidden",
  },
  header: {
    flexDirection: "row",
    justifyContent: "space-between",
    alignItems: "center",
    padding: 14,
  },
  headerLeft: { flex: 1, marginRight: 8 },
  diseaseName: { fontSize: 15, fontWeight: "700", color: "#3a2e10" },
  cause: { fontSize: 14, color: "#8a7a50", marginTop: 2 },
  headerRight: { alignItems: "flex-end" },
  probability: { fontSize: 18, fontWeight: "800", color: "#e6a817" },
  chevron: { fontSize: 13, color: "#8a7a50", marginTop: 2 },
  body: {
    borderTopWidth: 1,
    borderTopColor: "#f0e8d0",
    padding: 14,
    gap: 12,
  },
  section: { gap: 4 },
  sectionTitle: {
    fontSize: 15,
    fontWeight: "700",
    color: "#5a4a20",
    textTransform: "uppercase",
    letterSpacing: 0.5,
  },
  sectionText: { fontSize: 16, color: "#3a2e10", lineHeight: 22 },
  bulletItem: { fontSize: 16, color: "#3a2e10", lineHeight: 22 },
});
