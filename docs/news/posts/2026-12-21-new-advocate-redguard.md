---
title: "Redguard Achieves MAS Advocate Status"
date: 2026-12-21
authors: [carlos, sven]
slug: new-advocate-redguard
---

We are very happy to announce that [**Redguard**](https://www.redguard.ch/) has officially been granted the **MAS Advocate** status, **the highest recognition possible within the OWASP Mobile Application Security (MAS) project**.

<center style="margin: 30px 0;">
<img style="width: 30%; border-radius: 10px" src="/assets/redguard-logo.png"/>
</center>

This status isn't handed out lightly. It's reserved for organizations that have demonstrated **consistent, high-impact contributions** over a sustained period, dedicating not just technical resources but genuine commitment and passion to the OWASP MAS project; going beyond occasional contributions, as outlined in our [official guidelines](https://mas.owasp.org/MASTG/0x02c-Acknowledgements/#mas-advocates). The path to MAS Advocate demands at least six months of proven, impactful support, and in reality often much longer depending on the scope and depth of contributions.

## Who is Redguard?

[Redguard](https://www.redguard.ch/) is a Swiss cybersecurity company with offices in Zurich and Bern. [Mobile application penetration testing](https://www.redguard.ch/en/services/penetration-testing/mobile-apps/) has been one of their core services for over ten years, with customers across finance, insurance, tech, industry, government, and more.

Since 2022, [@bernhste](https://github.com/bernhste) (Stefan Bernhardsgrütter) has been their dedicated **Practice Lead Mobile Security**, backed by an internal Community of Practice of mobile security enthusiasts and a dedicated annual time budget to advance mobile security inside the company and for their customers.

<center style="margin: 30px 0;">
<img style="width: 60%; border-radius: 10px" src="/assets/news/mascon-stefan.jpeg"/>
</center>

MAS is the foundation of everything they do in mobile security: from their penetration tests, where every finding is mapped to the MASVS, to how they train new security testers, run their testing lab, and help customers, including large Swiss banks, build MAS into their own mobile app development and secure coding practices.

## High-impact Contributions

### MASTG

Redguard's most important contributions are in the MASTG itself, both as authors and as reviewers. Some highlights include:

- **PR [#3785](https://github.com/OWASP/mastg/pull/3785) (MASTG-KNOW-0142: Android DataStore)**: Stefan drove this new knowledge article on Jetpack DataStore, the modern replacement for `SharedPreferences`. He requested changes, rewrote large parts of the initial draft to focus on what matters for security testing, and, while testing the code himself, discovered that path traversal can be used to store DataStore files outside the expected `files/datastore/` directory, which he documented in the article.
- **PR [#3780](https://github.com/OWASP/mastg/pull/3780) (Port of MASTG-TEST-0071, Testing UIActivity Sharing)**: an in-depth review with 25 comments and suggestions that reshaped the iOS knowledge and best practice content around `UIActivityViewController`, pointing out the data leakage risks of custom `UIActivity` implementations and proposing a better demo structure showing both the failing and passing cases.
- **PR [#4010](https://github.com/OWASP/mastg/pull/4010) (TLS pinning best practice)**: multiple rounds of review on the new best practice for certificate pinning, improving the comparison of root CA, intermediate CA, and leaf key pinning, and proposing how to consolidate the related knowledge articles around a clear threat model.
- **Other reviews**, such as [#3271](https://github.com/OWASP/mastg/pull/3271) (Implicit Intents port), [#3410](https://github.com/OWASP/mastg/pull/3410) (MASTG-DEMO-0060, EncryptedSharedPreferences) and [#3573](https://github.com/OWASP/mastg/pull/3573) (keyboard caching best practices), always with concrete suggestions rather than just comments.

There's also more in progress, such as new Android network knowledge, test, demo, and best practice content ([#3617](https://github.com/OWASP/mastg/pull/3617)) and the migration of all existing frooky demos to the latest frooky version ([#4067](https://github.com/OWASP/mastg/pull/4067)). You can see all of Redguard's [merged pull requests](https://github.com/OWASP/mastg/pulls?q=%28involves%3Awischbgr+OR+involves%3Abernhste%29+and+state%3Amerged), as well as their involvement in [pull requests](https://github.com/OWASP/mastg/pulls?q=involves%3Awischbgr+OR+involves%3Abernhste) and [issues](https://github.com/OWASP/mastg/issues?q=involves%3Awischbgr%20OR%20involves%3Abernhste) on GitHub.

### MASWE

Ahead of the [MASWE v1.0.0 release](https://mas.owasp.org/news/2026/08/17/maswe-v100-release/), Stefan reviewed 17 weaknesses in [maswe#182](https://github.com/OWASP/maswe/pull/182), the PR that remapped, consolidated, and fully wrote all MASWE entries. His reviews went well beyond wording, for example:

- **Storage**: refining _Sensitive Data Stored Unencrypted in Private Storage_ and _Sensitive Data Stored Unencrypted Outside of Private Storage_, including encryption keys stored next to the data, insecure file permissions, and leaks through platform file sharing frameworks such as `MediaStore`, the Storage Access Framework, or the iOS document picker.
- **Crypto**: improving _Improper Cryptographic Key Generation_ and _Cryptographic Key Access Not Restricted_ with insecure key properties, hardware-backed key storage, and the right CWE mappings.
- **Authentication**: strengthening _Step-Up Authentication Not Implemented for Sensitive Actions_ (referencing NIST SP 800-63B), session termination, non-repudiation for critical actions (flagging that Android Protected Confirmation has been deprecated and proposing alternatives), and auto-fill support for credential providers, including passkeys.
- **Platform**: improving _Insecure Deep Links_, _Insecure Intents_, _Improper Use of the Clipboard_, and _WebViews Loading Untrusted Content_.
- **Resilience and Code**: _Root/Jailbreak Detection Not Implemented_, _Debug Artifacts Not Removed_ (adding backdoors and hidden debug switches), _Device Attestation Not Implemented_ (clarifying how to validate Android key attestation), _Use of Deprecated APIs or Functionality_, and _Current Platform Version Not Targeted_.

### frooky and frida-test

[frooky](https://github.com/frooky-org/frooky) is a great example of what happens when an advocate's own needs and the project's needs meet. Stefan first presented a similar idea internally at Redguard as [PARIS](https://www.redguard.ch/blog/2023/10/25/laufzeitanalyse-einer-mobile-app-in-paris/), a runtime analysis tool born from a familiar pentester frustration: writing yet another "Frankenstein" Frida script, stitched together from previous ones, just to see the value of a few arguments, and then getting output that looks different every time. At the same time, the MAS project was facing the same problem at scale: more and more MASTG demos used Frida, every script was written differently, and every output looked different, making the demos harder to read and impossible to evaluate consistently.

So Stefan and Carlos joined forces. What started as PR [#3359](https://github.com/OWASP/mastg/pull/3359) inside the MASTG kept growing until it became its own project: [**frooky**](https://github.com/frooky-org/frooky). Instead of writing hooks in code, you declare what you want to hook in a simple YAML file and get structured JSON output (NDJSON, one event per line) with a stable schema that can be parsed and evaluated automatically. On top of that, frooky supports named parameters, selecting specific overloads, decoders for complex types that are picked automatically (including flags and bit masks resolved at runtime from the actual Android version in use), output buffers that only get filled after the function returns, buffers whose length is given by another argument, and filters by stack trace or argument values to cut out noise from the OS and third-party libraries. frooky is now the **default for dynamic [MASTG demos](https://mas.owasp.org/MASTG/demos/)** that don't need to change the control flow of the app.

Because decoders must be tested against real runtime objects rather than mocks, Stefan also built [**frida-test**](https://github.com/bernhste/frida-test), a unit testing framework for Frida scripts that runs on Android emulators and iOS simulators in GitHub Actions, and released it as a standalone tool (also on [npm](https://www.npmjs.com/package/frida-test)) so anyone writing Frida agents can benefit from it.

You can watch Stefan and Carlos tell the full story and demo frooky in their MAScon Vienna talk, [_Let's Get Frooky: Structured Mobile DAST With Frida_](https://www.youtube.com/watch?v=Z6d606hG3zk). Also, Stefan's workshop at MAScon Berlin 2026, [_Off the Hook: Simplifying Function Hooking with frooky 1.0_](https://www.youtube.com/watch?v=SIaxgIyyUGM), is available.

Redguard also contributed the JSON-based demo results for the MAS test apps ([discussion #3261](https://github.com/OWASP/mastg/discussions/3261)), and earlier published the [MAS Reference App](https://github.com/Redguard/mas-reference-app), an Android app for validating automated testing tools such as vulnerability scanners.

## Active Participation in the MAS Task Force

Redguard has been an active member of the MAS Task Force since April 2025, regularly joining the monthly calls, sharing progress on all their OWASP MAS work, frooky and other initiatives, and helping shape decisions around MASTG v2 and the MAS standards in general.

## Spreading the Word

Redguard has also been actively promoting OWASP MAS:

- **OWASP MAScon Vienna 2026:** Stefan presented [_Let's get frooky: Structured Mobile DAST with Frida_](https://mas.owasp.org/news/2026/07/16/mascon-vienna-recap/) together with Carlos at the very first MAScon.
- **MAScon Berlin 2026:** a hands-on workshop, [_Off the Hook: Simplifying Function Hooking with frooky 1.0_](https://www.youtube.com/watch?v=SIaxgIyyUGM), and a lightning talk, [_It Finally Works (Mostly): Rewiring Mobile App Network Interception_](https://www.youtube.com/watch?v=TN6CZzH4AC4).
- **OWASP Switzerland Chapter:** a public talk on [_OWASP Mobile Application Security for Developers and Penetration Testers_](https://www.meetup.com/owaspswitzerland/events/300958621/).
- **Redguard Open Training:** a free, public, full-day training, [_Mobile Security für App-Entwickler und IT-Leiter_](https://isss.ch/veranstaltungeb-kurse/redguard-open-training-mobile-security-fuer-app-entwickler-und-it-leiter-inkl-live-hacking/), entirely built around how testers and developers use the MASTG.
- **ISSS webinar:** a public [session on mobile security](https://isss.ch/veranstaltungeb-kurse/mobile-security/) for the Information Security Society Switzerland, with MAS as its core framework.
- **Insomni'hack 2025:** Redguard dedicated its entire vendor booth in Lausanne to mobile app security, including a React Native mobile CTF, which they plan to release as a MAS Crackme together with a full write-up.
- **VIScon 2026 at ETH Zürich:** a [workshop](https://vis.ethz.ch/en/events/1136/) on hunting for bugs in the Swiss e-ID ecosystem, using MAS as the framework to assess whether the [e-ID wallet apps](https://github.com/swiyu-admin-ch) are hardened according to best practices.

## Congratulations

MAS continues to grow stronger thanks to the involvement of organizations such as NowSecure, Guardsquare, Vulnit, and Redguard, all of which invest real time and expertise into the project. Redguard's contributions to the MAS project have been invaluable, including their involvement in the MAS Task Force, PR reviews, and other collaborative efforts. Their work on Frooky, in particular, has been an excellent example of collaboration and has transformed the way we develop and execute dynamic demos in the MASTG. We are grateful for their long-standing commitment to the OWASP MAS project and for spreading awareness of MAS within the community.

On behalf of the full OWASP MAS project community, we congratulate Redguard on achieving MAS Advocate status. We look forward to continued collaboration and to seeing what comes next!

---

_Want to learn more about the MAS Advocate program or get involved? See our [contribution guidelines for MAS Advocates](https://mas.owasp.org/MASTG/0x02c-Acknowledgements/#mas-advocates) or reach out to the project leaders._
