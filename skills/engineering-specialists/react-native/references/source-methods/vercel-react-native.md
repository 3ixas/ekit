# React Native and Expo rules

One-line rules from Vercel's `react-native-skills` skill, grouped by its impact ratings. Each line stands alone; the upstream examples aren't bundled. Check a rule against the installed versions, and measure before applying a performance rule.

## List Performance (CRITICAL)

- Use FlashList for large lists
- Memoize list item components
- Stabilize callback references
- Avoid inline style objects
- Extract functions outside render
- Optimize images in lists
- Move expensive work outside items
- Use item types for heterogeneous lists

## Animation (HIGH)

- Animate only transform and opacity
- Use useDerivedValue for computed animations
- For animated press states, use GestureDetector with Gesture.Tap and shared values, not Pressable's onPressIn/onPressOut

## Navigation (HIGH)

- Use native stack and native tabs over JS navigators

## UI Patterns (HIGH)

- Use expo-image for all images
- Use Galeria for image lightboxes
- Use Pressable over TouchableOpacity
- Set contentInsetAdjustmentBehavior="automatic" on the root ScrollView for iOS safe areas, not a SafeAreaView wrapper
- Use contentInset, not padding, for ScrollView spacing that changes, such as for a keyboard or toolbar
- Use native context menus
- Use native modals when possible
- Measure a view with useLayoutEffect for its first size and onLayout for later changes
- Use StyleSheet.create or Nativewind

## State Management (MEDIUM)

- Keep the fewest state variables; derive the rest during render
- Use setState(prev => ...) when the next state depends on the current one
- Start state as undefined and fall back with ?? to the parent or server value, so the fallback stays reactive
- With React Compiler, destructure functions from hooks at the top of render
- With React Compiler, use .get() and .set() on Reanimated shared values, not .value

## Rendering (MEDIUM)

- Wrap text in Text components
- Don't use && when the value can be 0 or an empty string; React Native crashes rendering it outside Text

## Monorepo (MEDIUM)

- Keep native dependencies in app package
- Use single versions across packages

## Configuration (LOW)

- Use config plugins for custom fonts
- Re-export dependencies from a design system folder and import them from there
- Hoist Intl object creation
