import { StyleSheet, Text, View } from 'react-native';

export default function ContactsScreen() {
  return (
    <View style={styles.container}>
      <Text>Add your contacts' public keys here.</Text>
    </View>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, alignItems: 'center', justifyContent: 'center', padding: 16 },
});
