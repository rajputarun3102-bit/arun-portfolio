/**
 * SkillVerse Sound Effects Engine
 * Uses Web Audio API to generate sounds programmatically — no external files needed.
 */

const SoundEngine = {
    ctx: null,
    enabled: true,

    init() {
        this.ctx = new (window.AudioContext || window.webkitAudioContext)();
    },

    ensureCtx() {
        if (!this.ctx) this.init();
        if (this.ctx.state === 'suspended') this.ctx.resume();
    },

    toggle() {
        this.enabled = !this.enabled;
        const btn = document.getElementById('sound-toggle');
        if (btn) btn.textContent = this.enabled ? '🔊' : '🔇';
        return this.enabled;
    },

    // ==================== PLAYFUL CORRECT SOUND ====================
    // Bright ascending arpeggio — happy and rewarding
    playCorrect() {
        if (!this.enabled) return;
        this.ensureCtx();
        const ctx = this.ctx;
        const now = ctx.currentTime;

        // Major chord arpeggio going up
        const notes = [523.25, 659.25, 783.99, 1046.50]; // C5, E5, G5, C6
        notes.forEach((freq, i) => {
            const osc = ctx.createOscillator();
            const gain = ctx.createGain();
            osc.type = 'sine';
            osc.frequency.setValueAtTime(freq, now + i * 0.08);
            gain.gain.setValueAtTime(0.3, now + i * 0.08);
            gain.gain.exponentialRampToValueAtTime(0.001, now + i * 0.08 + 0.3);
            osc.connect(gain);
            gain.connect(ctx.destination);
            osc.start(now + i * 0.08);
            osc.stop(now + i * 0.08 + 0.35);
        });

        // Add a shimmer/sparkle layer
        const sparkle = ctx.createOscillator();
        const sparkleGain = ctx.createGain();
        sparkle.type = 'triangle';
        sparkle.frequency.setValueAtTime(1567.98, now + 0.3); // G6
        sparkleGain.gain.setValueAtTime(0.15, now + 0.3);
        sparkleGain.gain.exponentialRampToValueAtTime(0.001, now + 0.7);
        sparkle.connect(sparkleGain);
        sparkleGain.connect(ctx.destination);
        sparkle.start(now + 0.3);
        sparkle.stop(now + 0.75);
    },

    // ==================== WRONG ANSWER SOUND ====================
    // Descending minor tones — gentle but clear "oops"
    playWrong() {
        if (!this.enabled) return;
        this.ensureCtx();
        const ctx = this.ctx;
        const now = ctx.currentTime;

        // Descending notes with a minor feel
        const notes = [392.00, 349.23, 293.66]; // G4, F4, D4
        notes.forEach((freq, i) => {
            const osc = ctx.createOscillator();
            const gain = ctx.createGain();
            osc.type = 'sawtooth';
            osc.frequency.setValueAtTime(freq, now + i * 0.12);
            gain.gain.setValueAtTime(0.15, now + i * 0.12);
            gain.gain.exponentialRampToValueAtTime(0.001, now + i * 0.12 + 0.35);
            osc.connect(gain);
            gain.connect(ctx.destination);
            osc.start(now + i * 0.12);
            osc.stop(now + i * 0.12 + 0.4);
        });

        // Low rumble for emphasis
        const bass = ctx.createOscillator();
        const bassGain = ctx.createGain();
        bass.type = 'sine';
        bass.frequency.setValueAtTime(110, now);
        bassGain.gain.setValueAtTime(0.2, now);
        bassGain.gain.exponentialRampToValueAtTime(0.001, now + 0.5);
        bass.connect(bassGain);
        bassGain.connect(ctx.destination);
        bass.start(now);
        bass.stop(now + 0.55);
    },

    // ==================== LEVEL UP SOUND ====================
    // Triumphant fanfare — exciting and celebratory
    playLevelUp() {
        if (!this.enabled) return;
        this.ensureCtx();
        const ctx = this.ctx;
        const now = ctx.currentTime;

        // Fanfare melody
        const melody = [
            { freq: 523.25, time: 0,    dur: 0.15 },   // C5
            { freq: 523.25, time: 0.15, dur: 0.15 },   // C5
            { freq: 523.25, time: 0.30, dur: 0.15 },   // C5
            { freq: 659.25, time: 0.50, dur: 0.20 },   // E5
            { freq: 783.99, time: 0.75, dur: 0.40 },   // G5
        ];

        melody.forEach(note => {
            const osc = ctx.createOscillator();
            const gain = ctx.createGain();
            osc.type = 'square';
            osc.frequency.setValueAtTime(note.freq, now + note.time);
            gain.gain.setValueAtTime(0.2, now + note.time);
            gain.gain.exponentialRampToValueAtTime(0.001, now + note.time + note.dur + 0.05);
            osc.connect(gain);
            gain.connect(ctx.destination);
            osc.start(now + note.time);
            osc.stop(now + note.time + note.dur + 0.1);
        });

        // Rising shimmer
        const shimmer = ctx.createOscillator();
        const shimmerGain = ctx.createGain();
        shimmer.type = 'sine';
        shimmer.frequency.setValueAtTime(880, now + 0.8);
        shimmer.frequency.exponentialRampToValueAtTime(1760, now + 1.5);
        shimmerGain.gain.setValueAtTime(0.1, now + 0.8);
        shimmerGain.gain.exponentialRampToValueAtTime(0.001, now + 1.6);
        shimmer.connect(shimmerGain);
        shimmerGain.connect(ctx.destination);
        shimmer.start(now + 0.8);
        shimmer.stop(now + 1.7);
    },

    // ==================== ACHIEVEMENT UNLOCKED SOUND ====================
    // Magical chime — rewarding and mystical
    playAchievement() {
        if (!this.enabled) return;
        this.ensureCtx();
        const ctx = this.ctx;
        const now = ctx.currentTime;

        // Magical chime sequence
        const chimes = [
            { freq: 1318.51, time: 0 },    // E6
            { freq: 1567.98, time: 0.1 },   // G6
            { freq: 2093.00, time: 0.2 },   // C7
            { freq: 2637.02, time: 0.35 },  // E7
        ];

        chimes.forEach(chime => {
            const osc = ctx.createOscillator();
            const gain = ctx.createGain();
            osc.type = 'sine';
            osc.frequency.setValueAtTime(chime.freq, now + chime.time);
            gain.gain.setValueAtTime(0.25, now + chime.time);
            gain.gain.exponentialRampToValueAtTime(0.001, now + chime.time + 0.6);
            osc.connect(gain);
            gain.connect(ctx.destination);
            osc.start(now + chime.time);
            osc.stop(now + chime.time + 0.65);
        });

        // Harmonic ring
        const ring = ctx.createOscillator();
        const ringGain = ctx.createGain();
        ring.type = 'triangle';
        ring.frequency.setValueAtTime(1046.50, now + 0.5);
        ringGain.gain.setValueAtTime(0.15, now + 0.5);
        ringGain.gain.exponentialRampToValueAtTime(0.001, now + 1.2);
        ring.connect(ringGain);
        ringGain.connect(ctx.destination);
        ring.start(now + 0.5);
        ring.stop(now + 1.3);
    },

    // ==================== BUTTON CLICK SOUND ====================
    // Short, crisp click
    playClick() {
        if (!this.enabled) return;
        this.ensureCtx();
        const ctx = this.ctx;
        const now = ctx.currentTime;

        const osc = ctx.createOscillator();
        const gain = ctx.createGain();
        osc.type = 'sine';
        osc.frequency.setValueAtTime(800, now);
        osc.frequency.exponentialRampToValueAtTime(600, now + 0.05);
        gain.gain.setValueAtTime(0.2, now);
        gain.gain.exponentialRampToValueAtTime(0.001, now + 0.06);
        osc.connect(gain);
        gain.connect(ctx.destination);
        osc.start(now);
        osc.stop(now + 0.08);
    },

    // ==================== COIN COLLECT SOUND ====================
    // Classic coin pickup — bright and quick
    playCoin() {
        if (!this.enabled) return;
        this.ensureCtx();
        const ctx = this.ctx;
        const now = ctx.currentTime;

        const osc = ctx.createOscillator();
        const gain = ctx.createGain();
        osc.type = 'sine';
        osc.frequency.setValueAtTime(987.77, now);           // B5
        osc.frequency.setValueAtTime(1318.51, now + 0.06);   // E6
        gain.gain.setValueAtTime(0.25, now);
        gain.gain.exponentialRampToValueAtTime(0.001, now + 0.2);
        osc.connect(gain);
        gain.connect(ctx.destination);
        osc.start(now);
        osc.stop(now + 0.25);
    },

    // ==================== QUIZ COMPLETE SOUND ====================
    // Victory jingle based on score
    playQuizComplete(score) {
        if (!this.enabled) return;
        if (score >= 80) {
            this.playLevelUp();
        } else if (score >= 50) {
            this.playCorrect();
        } else {
            this.playWrong();
        }
    },

    // ==================== STREAK SOUND ====================
    // Fire crackle effect
    playStreak() {
        if (!this.enabled) return;
        this.ensureCtx();
        const ctx = this.ctx;
        const now = ctx.currentTime;

        for (let i = 0; i < 6; i++) {
            const osc = ctx.createOscillator();
            const gain = ctx.createGain();
            osc.type = 'sawtooth';
            const freq = 2000 + Math.random() * 3000;
            osc.frequency.setValueAtTime(freq, now + i * 0.05);
            gain.gain.setValueAtTime(0.05, now + i * 0.05);
            gain.gain.exponentialRampToValueAtTime(0.001, now + i * 0.05 + 0.08);
            osc.connect(gain);
            gain.connect(ctx.destination);
            osc.start(now + i * 0.05);
            osc.stop(now + i * 0.05 + 0.1);
        }
    }
};

// Initialize on first user interaction (required by browsers)
document.addEventListener('click', () => {
    if (!SoundEngine.ctx) SoundEngine.init();
}, { once: true });

/* Cinematic ambience and combat tones */
SoundEngine.startAmbient=function(){this.ensureCtx();if(this.ambient)return;const ctx=this.ctx;const master=ctx.createGain();master.gain.value=.045;master.connect(ctx.destination);const osc=ctx.createOscillator();osc.type='sine';osc.frequency.value=72;osc.connect(master);osc.start();this.ambient={osc,master};};
SoundEngine.playJourney=function(){this.ensureCtx();const c=this.ctx,n=c.currentTime;[110,146.8,220].forEach((f,i)=>{let o=c.createOscillator(),g=c.createGain();o.type='sine';o.frequency.value=f;g.gain.setValueAtTime(.0001,n+i*.15);g.gain.exponentialRampToValueAtTime(.08,n+i*.15+.08);g.gain.exponentialRampToValueAtTime(.0001,n+i*.15+1.4);o.connect(g);g.connect(c.destination);o.start(n+i*.15);o.stop(n+i*.15+1.5);});};
SoundEngine.playBattle=function(){this.ensureCtx();const c=this.ctx,n=c.currentTime;let o=c.createOscillator(),g=c.createGain();o.type='sawtooth';o.frequency.setValueAtTime(95,n);o.frequency.exponentialRampToValueAtTime(45,n+.7);g.gain.setValueAtTime(.18,n);g.gain.exponentialRampToValueAtTime(.001,n+.9);o.connect(g);g.connect(c.destination);o.start(n);o.stop(n+1);};
SoundEngine.playAttack=function(){this.ensureCtx();const c=this.ctx,n=c.currentTime;let o=c.createOscillator(),g=c.createGain();o.type='triangle';o.frequency.setValueAtTime(180,n);o.frequency.exponentialRampToValueAtTime(900,n+.18);g.gain.setValueAtTime(.2,n);g.gain.exponentialRampToValueAtTime(.001,n+.35);o.connect(g);g.connect(c.destination);o.start(n);o.stop(n+.4);};
SoundEngine.playVictory=function(){this.playLevelUp();setTimeout(()=>this.playAchievement(),180);};
