import { Text } from "react-native";
import { NavigationContainer } from "@react-navigation/native";
import { createNativeStackNavigator } from "@react-navigation/native-stack";
import { createBottomTabNavigator } from "@react-navigation/bottom-tabs";
import { StatusBar } from "expo-status-bar";

import HomeScreen from "./screens/HomeScreen";
import CameraScreen from "./screens/CameraScreen";
import ResultScreen from "./screens/ResultScreen";
import HistoryScreen from "./screens/HistoryScreen";

const Stack = createNativeStackNavigator();
const Tab = createBottomTabNavigator();

const HEADER_OPTS = {
  headerStyle: { backgroundColor: "#1a7a4a" },
  headerTintColor: "#fff",
  headerTitleStyle: { fontWeight: "bold" },
  contentStyle: { backgroundColor: "#f0f7f4" },
};

function ReconhecimentoStack() {
  return (
    <Stack.Navigator screenOptions={HEADER_OPTS}>
      <Stack.Screen name="Home" component={HomeScreen} options={{ title: "Plant Recon" }} />
      <Stack.Screen name="Camera" component={CameraScreen} options={{ title: "Fotografar Planta" }} />
      <Stack.Screen name="Result" component={ResultScreen} options={{ title: "Resultado da Análise" }} />
    </Stack.Navigator>
  );
}

export default function App() {
  return (
    <NavigationContainer>
      <StatusBar style="light" />
      <Tab.Navigator
        screenOptions={{
          headerShown: false,
          tabBarActiveTintColor: "#1a7a4a",
          tabBarInactiveTintColor: "#9ab8a8",
          tabBarStyle: {
            backgroundColor: "#fff",
            borderTopColor: "#e0ede7",
            borderTopWidth: 1,
            height: 64,
            paddingBottom: 10,
            paddingTop: 6,
          },
          tabBarLabelStyle: { fontSize: 12, fontWeight: "600" },
          tabBarIconStyle: { marginBottom: 0 },
        }}
      >
        <Tab.Screen
          name="Reconhecimento"
          component={ReconhecimentoStack}
          options={{
            tabBarIcon: ({ focused }) => (
              <Text style={{ fontSize: 24, lineHeight: 28 }}>🌿</Text>
            ),
          }}
        />
        <Tab.Screen
          name="Histórico"
          component={HistoryScreen}
          options={{
            headerShown: true,
            ...HEADER_OPTS,
            headerStyle: { backgroundColor: "#1a7a4a" },
            tabBarIcon: ({ focused }) => (
              <Text style={{ fontSize: 24, lineHeight: 28 }}>🕐</Text>
            ),
          }}
        />
      </Tab.Navigator>
    </NavigationContainer>
  );
}
