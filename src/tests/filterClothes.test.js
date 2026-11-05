import { filterClothes } from '../app/@clothes/_components/filterClothes';
import { describe, it, expect } from 'vitest';

describe('filterClothes.filterClothes', () => {
  it('returns clothes matching the temperature and season', () => {
    const clothes = [
      {
        id: 1,
        name: 'Summer jacket',
        type: 'jacket',
        layer: 'none',
        season: ['summer'],
        weather: [],
        warmth: 1,
        size: null,
        size_system: null,
      },
      {
        id: 2,
        name: 'Spring jacket',
        type: 'jacket',
        layer: 'none',
        season: ['spring'],
        weather: [],
        warmth: 1,
        size: null,
        size_system: null,
      },
    ];

    expect(filterClothes(20, undefined, clothes)).toEqual([clothes[0]]);
  });
});
