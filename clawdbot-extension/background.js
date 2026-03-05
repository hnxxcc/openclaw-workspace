// Clawdbot Browser Relay - Background Service Worker

const CONTROL_PORT = 18791;
let connectedTabs = new Set();
let debuggerAttached = false;

// Extension state
let isActive = false;
let currentTabId = null;

// Listen for popup messages
chrome.runtime.onMessage.addListener((message, sender, sendResponse) => {
  console.log('[Clawdbot] Received message:', message);
  
  if (message.action === 'attach') {
    attachTab(message.tabId);
    sendResponse({ success: true, tabId: message.tabId });
  } else if (message.action === 'detach') {
    detachTab(message.tabId);
    sendResponse({ success: true });
  } else if (message.action === 'getStatus') {
    sendResponse({ 
      isActive, 
      currentTabId, 
      connectedTabs: Array.from(connectedTabs) 
    });
  } else if (message.action === 'setActive') {
    isActive = message.value;
    updateIcon();
    sendResponse({ success: true });
  }
  
  return true;
});

// Attach debugger to a tab
function attachTab(tabId) {
  if (debuggerAttached) {
    console.log('[Clawdbot] Already attached to a tab');
    return;
  }
  
  try {
    chrome.debugger.attach({ tabId }, '1.3', () => {
      if (chrome.runtime.lastError) {
        console.error('[Clawdbot] Attach error:', chrome.runtime.lastError);
        return;
      }
      
      debuggerAttached = true;
      currentTabId = tabId;
      connectedTabs.add(tabId);
      isActive = true;
      
      console.log('[Clawdbot] Attached to tab:', tabId);
      updateIcon();
      
      // Notify popup
      chrome.runtime.sendMessage({ 
        action: 'attached', 
        tabId 
      }).catch(() => {});
    });
  } catch (error) {
    console.error('[Clawdbot] Attach failed:', error);
  }
}

// Detach debugger from a tab
function detachTab(tabId) {
  if (!debuggerAttached) {
    return;
  }
  
  try {
    chrome.debugger.detach({ tabId }, () => {
      debuggerAttached = false;
      currentTabId = null;
      connectedTabs.delete(tabId);
      isActive = false;
      
      console.log('[Clawdbot] Detached from tab:', tabId);
      updateIcon();
      
      // Notify popup
      chrome.runtime.sendMessage({ 
        action: 'detached', 
        tabId 
      }).catch(() => {});
    });
  } catch (error) {
    console.error('[Clawdbot] Detach failed:', error);
  }
}

// Update extension icon based on state
function updateIcon() {
  // Icon will be updated via popup
}

// Handle tab closure
chrome.tabs.onRemoved.addListener((tabId) => {
  if (connectedTabs.has(tabId)) {
    detachTab(tabId);
  }
});

// Handle debugger disconnect
chrome.debugger.onDetach.addListener((source, reason) => {
  console.log('[Clawdbot] Debugger detached:', source, reason);
  debuggerAttached = false;
  currentTabId = null;
  isActive = false;
  updateIcon();
});

console.log('[Clawdbot] Background service worker started');
