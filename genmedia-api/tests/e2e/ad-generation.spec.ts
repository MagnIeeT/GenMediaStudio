import { test, expect } from '@playwright/test';

test.describe('Ad Generation API', () => {
  test('should return an enhanced prompt when given a valid request', async ({ request }) => {
    // First, create a brand kit to use in the test
    const brandKitResponse = await request.post('/brand-kits', {
      data: {
        name: 'Test Brand Kit',
        colors: {
          primary_color: '#FF0000',
          secondary_color: '#00FF00',
          accent_color: '#0000FF',
        },
        logo_set: {
          horizontal_dark: 'https://example.com/logo_horizontal_dark.png',
          horizontal_light: 'https://example.com/logo_horizontal_light.png',
          vertical_dark: 'https://example.com/logo_vertical_dark.png',
          vertical_light: 'https://example.com/logo_vertical_light.png',
          square_dark: 'https://example.com/logo_square_dark.png',
          square_light: 'https://example.com/logo_square_light.png',
        },
        font_family: 'Arial',
      },
    });
    expect(brandKitResponse.status()).toBe(200);
    const brandKit = await brandKitResponse.json();

    const response = await request.post('/ad-generation/suggest-prompt', {
      data: {
        prompt: 'A picture of a cat',
        brand_kit_id: brandKit.id,
      },
    });
    expect(response.status()).toBe(200);
    const json = await response.json();
    expect(json).toHaveProperty('enhanced_prompt');
  });
});
