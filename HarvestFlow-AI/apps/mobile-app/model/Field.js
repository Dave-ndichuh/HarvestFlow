import { Model } from '@nozbe/watermelondb'
import { field, children, date, readonly } from '@nozbe/watermelondb/decorators'

export default class Field extends Model {
    static table = 'fields'
    static associations = {
        sensor_readings: { type: 'has_many', foreignKey: 'field_id' },
        recommendations: { type: 'has_many', foreignKey: 'field_id' },
    }

    @field('name') name
    @field('crop_type') cropType
    @date('planting_date') plantingDate
    @field('boundary_wkt') boundaryWkt
    @field('health_score') healthScore

    @children('sensor_readings') sensorReadings
    @children('recommendations') recommendations

    @readonly @date('created_at') createdAt
    @readonly @date('updated_at') updatedAt
}
