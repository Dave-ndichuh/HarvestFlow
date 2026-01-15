import { Database } from '@nozbe/watermelondb'
import SQLiteAdapter from '@nozbe/watermelondb/adapters/sqlite'

import schema from './schema'
import Field from './Field'
import Recommendation from './Recommendation'

// Use LokiJSAdapter for web development if needed, but assuming SQLite for Native
// For Expo/Web compatibility we might strictly need separate adapters
const adapter = new SQLiteAdapter({
    schema,
    // (You might want to comment out migrations if not yet created)
    // migrations,
    dbName: 'HarvestFlowDB',
    jsi: true, // faster on native
    onSetUpError: error => {
        console.log("DB Setup Error", error)
    }
})

export const database = new Database({
    adapter,
    modelClasses: [
        Field,
        Recommendation,
    ],
})
