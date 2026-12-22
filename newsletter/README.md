# Creator Team launch updates

This is a separate, server-side Resend Contacts integration for the public landing page. The browser posts only an email address, explicit consent, language, and a honeypot field. Resend's API key is read from a systemd credential and is never sent to the browser. Successful opt-ins go into a dedicated Resend segment; they are not mixed with BODY101 contacts.

## Before deployment

1. In Resend, create a segment named `Creator Team — launch updates` and record its ID.
2. Use an API key that can create/update contacts and assign segments. A sending-only key is not sufficient. Keep the key in `/etc/creator-team-newsletter/resend-api-key` with mode `0600`; do not put it in this repository or a browser bundle.
3. Configure `NEWSLETTER_SEGMENT_ID` and `NEWSLETTER_ALLOWED_ORIGIN` in the systemd unit/environment.
4. Add the Caddy route from `deploy/creator-team-newsletter.caddy` inside the existing `comments.zgo.design` site block, before its catch-all `reverse_proxy`.
5. Install and enable `deploy/creator-team-newsletter.service` only after the secret and segment are ready.
6. Broadcasts remain manual. Every campaign must contain Resend's `{{{RESEND_UNSUBSCRIBE_URL}}}` marker. Do not send to the segment until the copy and recipient count have been reviewed. Do not use Gleb's personal Gmail as `reply_to`; if nobody will monitor replies, use a no-reply address and say so in the footer (replies to an unmonitored address may bounce).

The static form targets `https://comments.zgo.design/newsletter/subscribe`; this route is not live until the service and Caddy route are installed. The endpoint accepts requests only from `https://girisimciler.zgo.design` and stores consent metadata with the Resend contact.
