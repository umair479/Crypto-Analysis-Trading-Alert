# 🎨 Website Features Quick Guide

## New Features & How to Use Them

### 1. **Dark/Light Mode Toggle** 🌙☀️
- **Location**: Top right corner of navbar
- **How to use**: Click the moon/sun icon
- **Benefit**: Reduces eye strain, saves preference automatically
- **Storage**: Saved in browser localStorage

### 2. **Enhanced Dashboard** 📊
- **Sections**:
  - Status Cards with real-time data
  - Price Action & Signals Chart
  - Technical Indicators Chart
  - MACD Indicator Chart
  - Signals Summary
  - Recent Signals List

- **Time Period Controls**: 4H, 12H, 24H, 3D
- **Refresh Button**: Updates all data immediately
- **Auto-refresh**: Every 60 seconds for signals

### 3. **Advanced Signals Page** 📡
- **Search Functionality**: Type in search box to find specific signals
- **Filter by Type**: 
  - All Types (default)
  - Buy Signals (🟢)
  - Sell Signals (🔴)
- **Filter by Date**: Select a specific date
- **Clear Filters**: Reset all filters with one click
- **Signal Details**: Price, RSI, SMA, and timestamp
- **Telegram Status**: Shows if signal was sent to Telegram

### 4. **Analytics Page** 📈
- **Charts Included**:
  - Signal Distribution (Pie/Bar chart)
  - Price Volatility (Line chart)
  - Volume Analysis (Bar chart)
  - RSI Distribution (Area chart)
- **Auto-refresh**: Updates every 5 minutes
- **Responsive**: Adapts to all screen sizes

### 5. **Smart Notifications** 💬
- **Types**:
  - ✓ Success (Green)
  - ✕ Error (Red)
  - ⚠ Warning (Orange)
  - ℹ Info (Blue)
- **Auto-dismiss**: Closes after 3 seconds (customizable)
- **Manual close**: Click the X button
- **Position**: Fixed at top-right of screen

### 6. **Mobile-Friendly Design** 📱
- **Responsive Breakpoints**:
  - Desktop: Full layout (1200px+)
  - Tablet: 2-column grid (768px-1200px)
  - Mobile: 1-column layout (<768px)
  
- **Mobile Menu**: Hamburger menu appears on small screens
- **Touch-friendly**: Larger buttons and spacing
- **Readable**: Responsive font sizes

### 7. **Smooth Animations** ✨
- **Hover Effects**:
  - Cards lift up when hovered
  - Buttons change color and glow
  - Icons pulse gently

- **Transitions**:
  - Fade-in on page load
  - Slide-in for notifications
  - Smooth color transitions

### 8. **Better Color Scheme** 🎨

#### Dark Mode (Default)
- Primary: Cyan (#00d4ff)
- Secondary: Lime (#00ff88)
- Success: Bright Green (#00ff00)
- Danger: Bright Red (#ff3333)
- Background: Deep Blue (#0a0e27)

#### Light Mode
- Primary: Blue (#0085d1)
- Secondary: Green (#00b368)
- Success: Teal (#06a77d)
- Danger: Red (#e63946)
- Background: Light Gray (#f8f9fa)

## Keyboard Shortcuts

| Action | Shortcut |
|--------|----------|
| Focus Search | Type directly on signals page |
| Clear Filters | Click "Clear" button |
| Go to Dashboard | Click dashboard icon in navbar |
| Go to Signals | Click signals icon in navbar |
| Go to Analytics | Click analytics icon in navbar |

## Tips & Tricks 💡

1. **Search Tips**
   - Use partial text to find signals
   - Search is case-insensitive
   - Supports multiple keywords

2. **Filtering Tips**
   - Combine multiple filters for precise results
   - Clear filters to start fresh
   - Filtered results update instantly

3. **Performance Tips**
   - Use time period controls to focus on recent data
   - Close notifications to reduce clutter
   - Refresh page if data seems stale

4. **Mobile Tips**
   - Swipe to scroll horizontally on charts
   - Pinch to zoom on mobile devices
   - Use landscape mode for better chart visibility

## Accessibility Features ♿

- ✅ Proper color contrast ratios
- ✅ Keyboard navigation support
- ✅ Focus indicators on interactive elements
- ✅ Semantic HTML structure
- ✅ ARIA labels where needed
- ✅ Alt text for icons

## Browser Support 🌐

| Browser | Support | Min Version |
|---------|---------|------------|
| Chrome | ✅ Full | 80+ |
| Firefox | ✅ Full | 75+ |
| Safari | ✅ Full | 13+ |
| Edge | ✅ Full | 80+ |
| IE | ❌ Not supported | - |

## Responsive Breakpoints 📐

| Device | Width | Columns |
|--------|-------|---------|
| Mobile | < 480px | 1 |
| Phone | 480-768px | 1 |
| Tablet | 768-1024px | 2 |
| Desktop | > 1024px | 3-4 |

## Customization

### Change Theme Color
Edit `static/css/style.css`:
```css
:root[data-theme="dark"] {
    --primary-color: #your-color;
}
```

### Change Notification Duration
In JavaScript files, adjust:
```javascript
showNotification('Message', 'type', 5000); // 5 seconds
```

### Adjust Auto-refresh Rate
In dashboard.html:
```javascript
setInterval(updateStatus, 60000); // 60 seconds
```

## Troubleshooting 🔧

### Issue: Theme not saving
- **Solution**: Clear browser cookies and localStorage, then try again

### Issue: Notifications not showing
- **Solution**: Check browser console for errors (F12)

### Issue: Charts not loading
- **Solution**: Ensure API endpoints are responding correctly

### Issue: Mobile menu not working
- **Solution**: Check if JavaScript is enabled in browser

### Issue: Slow performance
- **Solution**: Disable auto-refresh, close extra tabs

## FAQ ❓

**Q: Can I use both dark and light mode?**
A: Yes! Click the theme toggle button anytime to switch.

**Q: Will my theme preference be saved?**
A: Yes! Your choice is saved in browser storage.

**Q: Can I customize the colors?**
A: Yes! Edit the CSS variables in style.css.

**Q: Does this work on mobile?**
A: Yes! The site is fully responsive and mobile-friendly.

**Q: Can I filter signals by multiple criteria?**
A: Yes! Use search, type filter, and date filter together.

**Q: How often do charts update?**
A: Dashboard updates every 60 seconds, Analytics every 5 minutes.

## Support & Feedback 📧

Found an issue or have suggestions? Check the main README.md for support information.

---

**Last Updated**: March 2, 2026
**Version**: 2.0 (Enhanced UI/UX)
