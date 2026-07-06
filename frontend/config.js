import { Platform } from "react-native";

// Web roda no próprio browser da máquina → localhost funciona direto.
// Dispositivo físico (Android/iOS) precisa do IP da máquina na rede local.
// Android Emulator usa 10.0.2.2 no lugar de localhost.
const DEVICE_IP = "192.168.10.104";

export const API_BASE_URL =
  Platform.OS === "web" ? "http://localhost:8000" : `http://${DEVICE_IP}:8000`;
