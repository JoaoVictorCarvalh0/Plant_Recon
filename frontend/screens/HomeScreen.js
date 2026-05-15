import { useState } from "react";
import {
  View,
  Text,
  TouchableOpacity,
  StyleSheet,
  Alert,
  Platform,
} from "react-native";
import * as ImagePicker from "expo-image-picker";

export default function HomeScreen({ navigation }) {
  const [preview, setPreview] = useState(null);

  async function pickFromGallery() {
    const permission = await ImagePicker.requestMediaLibraryPermissionsAsync();
    if (!permission.granted) {
      Alert.alert("Permissão necessária", "Permita o acesso à galeria nas configurações.");
      return;
    }

    const result = await ImagePicker.launchImageLibraryAsync({
      mediaTypes: ["images"],
      quality: 0.85,
      base64: false,
    });

    if (!result.canceled && result.assets.length > 0) {
      const asset = result.assets[0];
      setPreview(asset.uri);
      navigation.navigate("Result", { imageUri: asset.uri });
    }
  }

  return (
    <View style={styles.container}>
      <View style={styles.hero}>
        <Text style={styles.icon}>🌿</Text>
        <Text style={styles.title}>Plant Recon</Text>
        <Text style={styles.subtitle}>
          Fotografe uma pimenta e descubra a espécie e possíveis doenças
        </Text>
      </View>

      <View style={styles.buttonGroup}>
        <TouchableOpacity
          style={[styles.btn, styles.btnPrimary]}
          onPress={() => navigation.navigate("Camera")}
          activeOpacity={0.85}
        >
          <Text style={styles.btnIcon}>📷</Text>
          <Text style={styles.btnText}>Usar Câmera</Text>
        </TouchableOpacity>

        <TouchableOpacity
          style={[styles.btn, styles.btnSecondary]}
          onPress={pickFromGallery}
          activeOpacity={0.85}
        >
          <Text style={styles.btnIcon}>🖼️</Text>
          <Text style={styles.btnText}>Escolher da Galeria</Text>
        </TouchableOpacity>
      </View>

      <View style={styles.info}>
        <Text style={styles.infoText}>
          Identificação via PlantNet + diagnóstico de doenças via Kindwise
        </Text>
      </View>
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: "#f0f7f4",
    paddingHorizontal: 24,
    justifyContent: "space-between",
    paddingVertical: 40,
  },
  hero: {
    alignItems: "center",
    marginTop: 20,
  },
  icon: {
    fontSize: 72,
    marginBottom: 16,
  },
  title: {
    fontSize: 32,
    fontWeight: "800",
    color: "#1a7a4a",
    marginBottom: 10,
  },
  subtitle: {
    fontSize: 16,
    color: "#4a7a60",
    textAlign: "center",
    lineHeight: 24,
    paddingHorizontal: 10,
  },
  buttonGroup: {
    gap: 16,
  },
  btn: {
    flexDirection: "row",
    alignItems: "center",
    justifyContent: "center",
    paddingVertical: 18,
    borderRadius: 16,
    gap: 10,
    ...Platform.select({
      web: { boxShadow: "0px 2px 6px rgba(0,0,0,0.12)" },
      default: {
        shadowColor: "#000",
        shadowOffset: { width: 0, height: 2 },
        shadowOpacity: 0.12,
        shadowRadius: 6,
        elevation: 4,
      },
    }),
  },
  btnPrimary: {
    backgroundColor: "#1a7a4a",
  },
  btnSecondary: {
    backgroundColor: "#fff",
    borderWidth: 2,
    borderColor: "#1a7a4a",
  },
  btnIcon: {
    fontSize: 22,
  },
  btnText: {
    fontSize: 18,
    fontWeight: "700",
    color: "#1a7a4a",
  },
  info: {
    alignItems: "center",
  },
  infoText: {
    fontSize: 12,
    color: "#8aaa99",
    textAlign: "center",
  },
});
