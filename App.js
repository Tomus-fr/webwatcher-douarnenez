import React, { useEffect, useState } from "react";
import { Text, View, Platform } from "react-native";
import * as Notifications from "expo-notifications";
import Constants from "expo-constants";
import { app } from "./firebaseConfig";

// Configuration de l’affichage des notifications sur le téléphone
Notifications.setNotificationHandler({
  handleNotification: async () => ({
    shouldShowAlert: true,
    shouldPlaySound: true,
    shouldSetBadge: false,
  }),
});

export default function App() {
  const [expoPushToken, setExpoPushToken] = useState("");
  const [notification, setNotification] = useState(false);

  async function registerForPushNotificationsAsync() {
    let token;
    if (Constants.isDevice) {
      const { status: existingStatus } = await Notifications.getPermissionsAsync();
      let finalStatus = existingStatus;

      if (existingStatus !== "granted") {
        const { status } = await Notifications.requestPermissionsAsync();
        finalStatus = status;
      }

      if (finalStatus !== "granted") {
        alert("Impossible d’obtenir la permission pour les notifications !");
        return;
      }

      token = (await Notifications.getExpoPushTokenAsync()).data;
      console.log("✅ Token Expo :", token);
      setExpoPushToken(token);
    } else {
      alert("Les notifications ne fonctionnent que sur un appareil physique.");
    }

    if (Platform.OS === "android") {
      Notifications.setNotificationChannelAsync("default", {
        name: "default",
        importance: Notifications.AndroidImportance.MAX,
        vibrationPattern: [0, 250, 250, 250],
        lightColor: "#FF231F7C",
      });
    }

    return token;
  }

  useEffect(() => {
    registerForPushNotificationsAsync();

    const subscription = Notifications.addNotificationReceivedListener((notification) => {
      console.log("🔔 Notification reçue :", notification);
      setNotification(notification);
    });

    return () => subscription.remove();
  }, []);

  return (
    <View
      style={{
        flex: 1,
        justifyContent: "center",
        alignItems: "center",
        backgroundColor: "#f0f8ff",
        padding: 20,
      }}
    >
      <Text style={{ fontSize: 24, fontWeight: "bold", marginBottom: 10 }}>
        ⛽ WebWatcher Douarnenez
      </Text>

      <Text style={{ fontSize: 16, marginBottom: 20, textAlign: "center" }}>
        Recevez une notification dès qu’un prix de carburant change
      </Text>

      {expoPushToken ? (
        <>
          <Text style={{ color: "green", marginBottom: 10 }}>
            ✅ Notifications actives
          </Text>
          <Text
            style={{
              fontSize: 12,
              paddingHorizontal: 20,
              textAlign: "center",
              color: "gray",
            }}
          >
            Token Expo :
            {"\n"}
            {expoPushToken}
          </Text>
        </>
      ) : (
        <Text>Obtention du token...</Text>
      )}

      {notification && (
        <View
          style={{
            marginTop: 20,
            backgroundColor: "#fff",
            padding: 10,
            borderRadius: 8,
            shadowColor: "#000",
            shadowOpacity: 0.1,
            shadowRadius: 4,
          }}
        >
          <Text style={{ fontWeight: "bold" }}>Dernière notification reçue :</Text>
          <Text>{notification.request.content.title}</Text>
          <Text>{notification.request.content.body}</Text>
        </View>
      )}
    </View>
  );
}
