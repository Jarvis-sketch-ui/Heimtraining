// Nur für die Nachricht bei Abstürzen. Speichert nichts und ändert keine Seite
self.addEventListener('push', e => e.waitUntil(self.registration.showNotification('Mantaro: neuer Fehler', { body: 'In der App ist etwas schiefgelaufen. Tippe, um es anzusehen.', tag: 'absturz', renotify: true, icon: '../../icons/icon-manta-180.png' })));
self.addEventListener('notificationclick', e => { e.notification.close(); e.waitUntil(self.clients.matchAll({ type: 'window' }).then(l => l.length ? l[0].focus() : self.clients.openWindow('./'))); });
