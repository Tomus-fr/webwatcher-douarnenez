import * as Notifications from 'expo-notifications';
import { useEffect, useState } from 'react';
import { Button, Text, View } from 'react-native';

export default function App() {
  const [expoPushToken, setExpoPushToken] = useState('');

  useEffect(() => {
    registerForPushNotificationsAsync().then(token => setExpoPushToken(token));
  }, []);

  async function registerForPushNotificationsAsync() {
    const { status: existingStatus } = await Notifications.getPermissionsAsync();
    let finalStatus = existingStatus;

    if (existingStatus !== 'granted') {
      const { status } = await Notifications.requestPermissionsAsync();
      finalStatus = status;
    }

    if (finalStatus !== 'granted') {
      alert('Permission refusée pour les notifications');
      return;
    }

    const tokenData = await Notifications.getExpoPushTokenAsync();
    console.log('✅ Token Expo :', tokenData.data);
    return tokenData.data;
  }

  return (
    <View style={{ flex: 1, justifyContent: 'center', alignItems: 'center' }}>
      <Text>📱 WebWatcher Douarnenez</Text>
      <Button title="Afficher mon token Expo" onPress={() => alert(expoPushToken)} />
    </View>
  );
}
