import { appSchema, tableSchema } from '@nozbe/watermelondb'

export default appSchema({
    version: 1,
    tables: [
        tableSchema({
            name: 'fields',
            columns: [
                { name: 'name', type: 'string' },
                { name: 'crop_type', type: 'string' },
                { name: 'planting_date', type: 'number' }, // Timestamp
                { name: 'boundary_wkt', type: 'string', isOptional: true },
                { name: 'health_score', type: 'number', isOptional: true },
                { name: 'created_at', type: 'number' },
                { name: 'updated_at', type: 'number' },
            ]
        }),
        tableSchema({
            name: 'sensor_readings',
            columns: [
                { name: 'field_id', type: 'string', isIndexed: true },
                { name: 'sensor_id', type: 'string' },
                { name: 'soil_moisture', type: 'number' },
                { name: 'temperature', type: 'number' },
                { name: 'nitrogen_level', type: 'number' },
                { name: 'created_at', type: 'number' }, // time
            ]
        }),
        tableSchema({
            name: 'recommendations',
            columns: [
                { name: 'field_id', type: 'string', isIndexed: true },
                { name: 'type', type: 'string' }, // IRRIGATE, FERTILIZE
                { name: 'status', type: 'string' }, // PENDING, APPROVED
                { name: 'reasoning', type: 'string' },
                { name: 'created_at', type: 'number' },
            ]
        }),
    ]
})
