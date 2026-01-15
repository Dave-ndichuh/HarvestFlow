import { Model } from '@nozbe/watermelondb'
import { field, relation, date, readonly } from '@nozbe/watermelondb/decorators'

export default class Recommendation extends Model {
    static table = 'recommendations'
    static associations = {
        fields: { type: 'belongs_to', key: 'field_id' },
    }

    @field('type') type
    @field('status') status
    @field('reasoning') reasoning

    @relation('fields', 'field_id') field

    @readonly @date('created_at') createdAt
}
