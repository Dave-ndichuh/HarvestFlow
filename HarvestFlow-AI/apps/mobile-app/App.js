import React, { useState, useEffect } from 'react';
import { StyleSheet, Text, View, FlatList, TextInput, TouchableOpacity, SafeAreaView, ScrollView } from 'react-native';
import { ApolloClient, InMemoryCache, ApolloProvider, useQuery, gql } from '@apollo/client';
import { database } from './model';

// Initialize Apollo Client
const client = new ApolloClient({
  uri: 'http://localhost:8000/graphql', // Use 10.0.2.2 for Android Emulator
  cache: new InMemoryCache()
});

const GET_FIELDS = gql`
  query GetFields {
    myFields {
      id
      name
      cropType
      healthScore
    }
  }
`;

// Chat Component (Mock for now, will connect to RAG later)
const AgronomistChat = () => {
  const [query, setQuery] = useState('');
  const [messages, setMessages] = useState([
    { id: 1, text: "Hello! I'm your AI Agronomist. How are your fields today?", sender: 'bot' }
  ]);

  const sendQuery = () => {
    if (!query.trim()) return;
    const userMsg = { id: Date.now(), text: query, sender: 'user' };
    setMessages(prev => [...prev, userMsg]);
    setTimeout(() => {
      const botMsg = { id: Date.now() + 1, text: `I've analyzed the sensors. Soil moisture is low in Field 2.`, sender: 'bot' };
      setMessages(prev => [...prev, botMsg]);
    }, 1000);
    setQuery('');
  }

  return (
    <View style={styles.chatContainer}>
      <Text style={styles.sectionTitle}>Conversational Agronomist</Text>
      <ScrollView style={styles.chatBox}>
        {messages.map(m => (
          <View key={m.id} style={[styles.msgBubble, m.sender === 'user' ? styles.userMsg : styles.botMsg]}>
            <Text style={styles.msgText}>{m.text}</Text>
          </View>
        ))}
      </ScrollView>
      <View style={styles.inputRow}>
        <TextInput style={styles.input} placeholder="Ask about your crops..." value={query} onChangeText={setQuery} />
        <TouchableOpacity style={styles.sendBtn} onPress={sendQuery}>
          <Text style={styles.btnText}>Send</Text>
        </TouchableOpacity>
      </View>
    </View>
  );
};

const MainScreen = () => {
  const { loading, error, data } = useQuery(GET_FIELDS);

  // Combine local offline data with server data (Strategy: Server First, Fallback Local)
  // For this MVP, we just show Server Data

  const displayFields = data?.myFields || [];

  return (
    <SafeAreaView style={styles.container}>
      <View style={styles.header}>
        <Text style={styles.headerTitle}>HarvestFlow AI</Text>
        <View style={styles.statusBadge}>
          <Text style={styles.statusText}>CONNECTED</Text>
        </View>
      </View>

      <View style={styles.content}>
        <Text style={styles.sectionTitle}>My Fields (Live Data)</Text>
        {loading && <Text>Loading fields...</Text>}
        {error && <Text>Error connecting to Core API</Text>}

        <FlatList
          data={displayFields}
          keyExtractor={item => item.id.toString()}
          renderItem={({ item }) => (
            <View style={styles.card}>
              <Text style={styles.cardTitle}>{item.name}</Text>
              <Text style={styles.cardSubtitle}>{item.cropType} • Health: {item.healthScore}%</Text>
            </View>
          )}
          ListEmptyComponent={!loading && <Text style={styles.emptyText}>No fields found.</Text>}
        />

        <AgronomistChat />
      </View>
    </SafeAreaView>
  );
};

export default function App() {
  return (
    <ApolloProvider client={client}>
      <MainScreen />
    </ApolloProvider>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#F5F5F5',
    paddingTop: 40,
  },
  header: {
    padding: 20,
    backgroundColor: '#1B4332',
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
  },
  headerTitle: {
    color: '#FFF',
    fontSize: 24,
    fontWeight: 'bold',
  },
  statusBadge: {
    backgroundColor: '#40916C',
    paddingHorizontal: 8,
    paddingVertical: 4,
    borderRadius: 4,
  },
  statusText: {
    color: '#FFF',
    fontSize: 10,
    fontWeight: 'bold',
  },
  content: {
    flex: 1,
    padding: 20,
  },
  sectionTitle: {
    fontSize: 18,
    fontWeight: '600',
    color: '#333',
    marginBottom: 10,
    marginTop: 20,
  },
  card: {
    backgroundColor: '#FFF',
    padding: 15,
    borderRadius: 12,
    marginBottom: 10,
    shadowColor: '#000',
    shadowOpacity: 0.05,
    shadowOffset: { width: 0, height: 2 },
    shadowRadius: 4,
    elevation: 2,
  },
  cardTitle: {
    fontSize: 16,
    fontWeight: 'bold',
    color: '#1B4332',
  },
  cardSubtitle: {
    fontSize: 14,
    color: '#666',
    marginTop: 4,
  },
  chatContainer: {
    flex: 1,
    marginTop: 10,
    borderTopWidth: 1,
    borderTopColor: '#DDD',
  },
  chatBox: {
    flex: 1,
    backgroundColor: '#FFF',
    borderRadius: 12,
    padding: 10,
    marginBottom: 10,
  },
  msgBubble: {
    padding: 10,
    borderRadius: 12,
    marginBottom: 8,
    maxWidth: '80%',
  },
  userMsg: {
    backgroundColor: '#D8F3DC',
    alignSelf: 'flex-end',
  },
  botMsg: {
    backgroundColor: '#E9ECEF',
    alignSelf: 'flex-start',
  },
  msgText: {
    fontSize: 14,
    color: '#333',
  },
  inputRow: {
    flexDirection: 'row',
  },
  input: {
    flex: 1,
    backgroundColor: '#FFF',
    borderRadius: 20,
    paddingHorizontal: 15,
    height: 40,
    marginRight: 10,
    borderWidth: 1,
    borderColor: '#DDD',
  },
  sendBtn: {
    backgroundColor: '#1B4332',
    justifyContent: 'center',
    paddingHorizontal: 20,
    borderRadius: 20,
  },
  btnText: {
    color: '#FFF',
    fontWeight: 'bold',
  },
  emptyText: {
    fontStyle: 'italic',
    color: '#999',
  }
});
