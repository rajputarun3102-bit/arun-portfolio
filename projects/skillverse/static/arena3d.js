/**
 * SkillVerse 3D Dynamic Battle Arena Engine
 * Built with Three.js WebGL
 * 
 * Features:
 * - Fluid 3D Third-Person Character Movement (WASD, Sprint, Jump, Dodge Roll)
 * - Articulated Humanoid 3D Character Rig with Class Weapons (Swords, Staves, Daggers)
 * - Real-Time Dynamic Combat: 3-Hit Melee Combos, Ranged Projectiles, Shield Blocking
 * - Smart 3D Monster AI with Telegraphed Attacks & Danger Telegraphs
 * - Dynamic Procedural Arenas (Enchanted Colosseum, Cyber Matrix, Magma Pit, Celestial Void)
 * - Moving Platforms, Hazard Vents & Collectible Power-Up Orbs
 * - Cinematic Python Ultimate Spell VFX (Meteor Crash & Shockwaves)
 */

window.Arena3D = (function () {
    let container, scene, camera, renderer, clock;
    let hero, monster;
    let currentBiome = 'forest';
    let cameraMode = 'follow'; // 'follow', 'iso', 'cinematic'
    let isPaused = false;
    let initialized = false;
    let pythonActionMode = true;
    let pythonActionExecuting = false;

    // Arena elements
    let arenaFloor, arenaWalls = [], arenaProps = [], movingPlatforms = [], collectibleOrbs = [], hazardVents = [];
    let particleSystems = [];
    let activeProjectiles = [];
    let dynamicLights = [];
    let telegraphMeshes = [];

    // Combat & Input State
    const keys = { w: false, a: false, s: false, d: false, shift: false, space: false, q: false, e: false };
    let mouse = { x: 0, y: 0, down: false, rightDown: false };
    let cameraOrbit = { yaw: 0, pitch: 0.28, distance: 16 };
    let isMouseDown = false;
    let prevMouseX = 0, prevMouseY = 0;

    // Player Hero State
    const player = {
        mesh: null,
        weaponMesh: null,
        shieldMesh: null,
        auraMesh: null,
        x: 0, y: 0, z: 8,
        vx: 0, vy: 0, vz: 0,
        rotation: Math.PI,
        speed: 12,
        isGrounded: true,
        isDodging: false,
        isBlocking: false,
        isAttacking: false,
        comboStep: 0,
        comboTimer: 0,
        attackCooldown: 0,
        skillCooldown: 0,
        dodgeCooldown: 0,
        dodgeTimer: 0,
        invulnerable: false,
        health: 100,
        maxHealth: 100,
        stamina: 100,
        maxStamina: 100,
        mana: 100,
        maxMana: 100,
        heroClass: 'pymancer',
        classColor: 0x8b5cf6,
        comboCount: 0,
        comboResetTimer: 0,
        runCycle: 0
    };

    // Monster Boss State
    const enemy = {
        mesh: null,
        health: 100,
        maxHealth: 100,
        name: 'Monster',
        isBoss: false,
        x: 0, y: 0, z: -8,
        vx: 0, vy: 0, vz: 0,
        rotation: 0,
        state: 'idle', // 'idle', 'chase', 'windup', 'attack', 'stagger', 'dead'
        stateTimer: 0,
        attackCooldown: 2.0,
        attackWindup: 0.8,
        attackType: 'melee',
        targetX: 0, targetZ: 0,
        staggerTimer: 0,
        phase: 1,
        enraged: false,
        walkCycle: 0
    };

    // Biome Themes
    const BIOMES = {
        forest: {
            name: 'Enchanted Forest Ruins',
            skyColor: 0x0f241a,
            groundColor: 0x1d3a2b,
            groundAccent: 0x2e5c3e,
            ambientColor: 0xa7f3d0,
            sunColor: 0xfef08a,
            fogColor: 0x0d1f17,
            accentGlow: 0x10b981,
            columnMat: 0x94a3b8,
            particles: 'leaves'
        },
        cyber: {
            name: 'Cyber Matrix Grid',
            skyColor: 0x050816,
            groundColor: 0x0b112c,
            groundAccent: 0x06b6d4,
            ambientColor: 0x38bdf8,
            sunColor: 0xec4899,
            fogColor: 0x050816,
            accentGlow: 0x00f0ff,
            columnMat: 0x1e293b,
            particles: 'data'
        },
        magma: {
            name: 'Infernal Magma Cavern',
            skyColor: 0x1c0606,
            groundColor: 0x221010,
            groundAccent: 0xef4444,
            ambientColor: 0xf97316,
            sunColor: 0xfbbf24,
            fogColor: 0x1a0505,
            accentGlow: 0xf97316,
            columnMat: 0x292524,
            particles: 'embers'
        },
        void: {
            name: 'Celestial Void Sanctum',
            skyColor: 0x0a0618,
            groundColor: 0x160d33,
            groundAccent: 0x8b5cf6,
            ambientColor: 0xc084fc,
            sunColor: 0xe879f9,
            fogColor: 0x080414,
            accentGlow: 0xa855f7,
            columnMat: 0x312e81,
            particles: 'stars'
        }
    };

    // ==================== INITIALIZATION ====================

    function init(domContainerId, config) {
        container = document.getElementById(domContainerId);
        if (!container) {
            console.error('Arena3D: Container not found:', domContainerId);
            return;
        }

        // Clean container
        container.innerHTML = '';
        container.style.position = 'relative';
        container.style.overflow = 'hidden';

        clock = new THREE.Clock();

        // 1. Scene
        scene = new THREE.Scene();

        // 2. Camera
        const aspect = container.clientWidth / (container.clientHeight || 450);
        camera = new THREE.PerspectiveCamera(52, aspect, 0.1, 1000);
        camera.position.set(0, 10, 20);

        // 3. Renderer with high visual fidelity
        renderer = new THREE.WebGLRenderer({ antialias: true, alpha: false, powerPreference: 'high-performance' });
        renderer.setSize(container.clientWidth, container.clientHeight || 450);
        renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
        renderer.shadowMap.enabled = true;
        renderer.shadowMap.type = THREE.PCFSoftShadowMap;
        renderer.toneMapping = THREE.ACESFilmicToneMapping;
        renderer.toneMappingExposure = 1.15;
        container.appendChild(renderer.domElement);

        // Configure player & enemy from incoming config
        if (config) {
            if (config.heroClass) player.heroClass = config.heroClass;
            if (config.heroHp) player.health = config.heroHp;
            if (config.heroMaxHp) player.maxHealth = config.heroMaxHp;
            if (config.monsterHp) enemy.health = config.monsterHp;
            if (config.monsterMaxHp) enemy.maxHealth = config.monsterMaxHp;
            if (config.monsterName) enemy.name = config.monsterName;
            if (config.isBoss !== undefined) enemy.isBoss = config.isBoss;

            // Map chapter to biome
            if (config.chapterId) {
                const chapterBiomes = { 1: 'forest', 2: 'cyber', 3: 'void', 4: 'forest', 5: 'magma' };
                currentBiome = chapterBiomes[config.chapterId] || 'forest';
            }
        }

        // Set class color
        const classColors = {
            pymancer: 0xa855f7,
            cyber_knight: 0xef4444,
            syntax_ranger: 0x22c55e,
            bug_hunter: 0x64748b,
            data_alchemist: 0xf59e0b
        };
        player.classColor = classColors[player.heroClass] || 0xa855f7;

        // Build 3D World
        setupEnvironment(currentBiome);
        buildHero();
        buildMonster();
        setupInputHandlers();
        createHUD();

        window.addEventListener('resize', onWindowResize);
        initialized = true;

        // Start render loop
        animate();
    }

    // ==================== ENVIRONMENT & ARENA ====================

    function setupEnvironment(biomeKey) {
        currentBiome = biomeKey;
        const theme = BIOMES[biomeKey] || BIOMES.forest;

        // Clear existing dynamic elements
        arenaWalls.forEach(w => scene.remove(w));
        arenaProps.forEach(p => scene.remove(p));
        movingPlatforms.forEach(mp => scene.remove(mp.mesh));
        collectibleOrbs.forEach(orb => scene.remove(orb.mesh));
        hazardVents.forEach(h => scene.remove(h.mesh));
        dynamicLights.forEach(l => scene.remove(l));
        telegraphMeshes.forEach(t => scene.remove(t));
        particleSystems.forEach(ps => scene.remove(ps.mesh));

        arenaWalls = [];
        arenaProps = [];
        movingPlatforms = [];
        collectibleOrbs = [];
        hazardVents = [];
        dynamicLights = [];
        telegraphMeshes = [];
        particleSystems = [];

        // Fog & Sky
        scene.background = new THREE.Color(theme.skyColor);
        scene.fog = new THREE.FogExp2(theme.fogColor, 0.022);

        // Ambient & Hemisphere Light
        const hemiLight = new THREE.HemisphereLight(theme.ambientColor, theme.groundColor, 0.7);
        hemiLight.position.set(0, 50, 0);
        scene.add(hemiLight);
        dynamicLights.push(hemiLight);

        // Directional Sun with Shadows
        const dirLight = new THREE.DirectionalLight(theme.sunColor, 1.4);
        dirLight.position.set(20, 40, 25);
        dirLight.castShadow = true;
        dirLight.shadow.mapSize.width = 2048;
        dirLight.shadow.mapSize.height = 2048;
        dirLight.shadow.camera.near = 0.5;
        dirLight.shadow.camera.far = 100;
        dirLight.shadow.camera.left = -30;
        dirLight.shadow.camera.right = 30;
        dirLight.shadow.camera.top = 30;
        dirLight.shadow.camera.bottom = -30;
        dirLight.shadow.bias = -0.0005;
        scene.add(dirLight);
        dynamicLights.push(dirLight);

        // Center Arena Glow PointLight
        const centerLight = new THREE.PointLight(theme.accentGlow, 2.0, 35, 1.5);
        centerLight.position.set(0, 3, 0);
        scene.add(centerLight);
        dynamicLights.push(centerLight);

        // 1. Procedural Colosseum Arena Floor (Diameter 46)
        if (arenaFloor) scene.remove(arenaFloor);
        const floorGeo = new THREE.CylinderGeometry(23, 24, 1.2, 48);

        // Dynamic floor canvas texture
        const canvas = document.createElement('canvas');
        canvas.width = 512;
        canvas.height = 512;
        const ctx = canvas.getContext('2d');
        ctx.fillStyle = '#' + theme.groundColor.toString(16).padStart(6, '0');
        ctx.fillRect(0, 0, 512, 512);

        // Concentric runic circles and grid
        ctx.strokeStyle = '#' + theme.groundAccent.toString(16).padStart(6, '0');
        ctx.lineWidth = 4;
        ctx.beginPath();
        ctx.arc(256, 256, 230, 0, Math.PI * 2);
        ctx.arc(256, 256, 170, 0, Math.PI * 2);
        ctx.arc(256, 256, 90, 0, Math.PI * 2);
        ctx.stroke();

        // Crosshairs / Star
        ctx.lineWidth = 2;
        for (let i = 0; i < 8; i++) {
            const rad = (i * Math.PI) / 4;
            ctx.beginPath();
            ctx.moveTo(256 + Math.cos(rad) * 90, 256 + Math.sin(rad) * 90);
            ctx.lineTo(256 + Math.cos(rad) * 230, 256 + Math.sin(rad) * 230);
            ctx.stroke();
        }

        const floorTex = new THREE.CanvasTexture(canvas);
        floorTex.wrapS = THREE.RepeatWrapping;
        floorTex.wrapT = THREE.RepeatWrapping;

        const floorMat = new THREE.MeshStandardMaterial({
            map: floorTex,
            roughness: 0.55,
            metalness: 0.25,
            color: 0xffffff
        });

        arenaFloor = new THREE.Mesh(floorGeo, floorMat);
        arenaFloor.position.y = -0.6;
        arenaFloor.receiveShadow = true;
        scene.add(arenaFloor);

        // Outer Protective Rune Ring
        const ringGeo = new THREE.RingGeometry(22.8, 23.4, 48);
        const ringMat = new THREE.MeshBasicMaterial({
            color: theme.accentGlow,
            side: THREE.DoubleSide,
            transparent: true,
            opacity: 0.8
        });
        const ringMesh = new THREE.Mesh(ringGeo, ringMat);
        ringMesh.rotation.x = -Math.PI / 2;
        ringMesh.position.y = 0.02;
        scene.add(ringMesh);
        arenaProps.push(ringMesh);

        // 2. Colosseum Perimeter Columns & Monoliths
        const columnCount = 14;
        for (let i = 0; i < columnCount; i++) {
            const angle = (i / columnCount) * Math.PI * 2;
            const radius = 22.5;
            const cx = Math.cos(angle) * radius;
            const cz = Math.sin(angle) * radius;
            const colHeight = 7 + (i % 3) * 2.5;

            const colGeo = new THREE.CylinderGeometry(0.8, 1.1, colHeight, 12);
            const colMat = new THREE.MeshStandardMaterial({
                color: theme.columnMat,
                roughness: 0.7,
                metalness: 0.1
            });
            const colMesh = new THREE.Mesh(colGeo, colMat);
            colMesh.position.set(cx, colHeight / 2 - 0.6, cz);
            colMesh.castShadow = true;
            colMesh.receiveShadow = true;
            scene.add(colMesh);
            arenaProps.push(colMesh);

            // Glowing Crystal / Torch atop alternate columns
            if (i % 2 === 0) {
                const crystalGeo = new THREE.OctahedronGeometry(0.65, 0);
                const crystalMat = new THREE.MeshStandardMaterial({
                    color: theme.accentGlow,
                    emissive: theme.accentGlow,
                    emissiveIntensity: 0.8,
                    roughness: 0.1,
                    metalness: 0.8
                });
                const crystal = new THREE.Mesh(crystalGeo, crystalMat);
                crystal.position.set(cx, colHeight - 0.2, cz);
                scene.add(crystal);
                arenaProps.push(crystal);

                const torchLight = new THREE.PointLight(theme.accentGlow, 0.9, 10, 2);
                torchLight.position.set(cx, colHeight + 0.3, cz);
                scene.add(torchLight);
                dynamicLights.push(torchLight);
            }
        }

        // 3. Dynamic Interactive Moving Platforms (2 Floating Platforms that gently oscillate)
        for (let p = 0; p < 2; p++) {
            const platGeo = new THREE.CylinderGeometry(2.5, 2.7, 0.5, 16);
            const platMat = new THREE.MeshStandardMaterial({
                color: theme.columnMat,
                roughness: 0.4,
                metalness: 0.5,
                emissive: theme.accentGlow,
                emissiveIntensity: 0.2
            });
            const platMesh = new THREE.Mesh(platGeo, platMat);
            const angle = p === 0 ? Math.PI * 0.25 : Math.PI * 1.25;
            platMesh.position.set(Math.cos(angle) * 12, 1.2, Math.sin(angle) * 12);
            platMesh.castShadow = true;
            platMesh.receiveShadow = true;
            scene.add(platMesh);
            movingPlatforms.push({
                mesh: platMesh,
                baseY: 1.2,
                speed: 1.2 + p * 0.4,
                offset: p * Math.PI
            });
        }

        // 4. Dynamic Collectible Power-Up Orbs (Health & Attack Surge)
        spawnCollectibleOrb(9, 1, 3, 'health', 0x22c55e);
        spawnCollectibleOrb(-9, 1, -3, 'mana', 0x38bdf8);
        spawnCollectibleOrb(0, 1, -12, 'boost', 0xf59e0b);

        // 5. Dynamic Hazard Vents (Lava / Electric Vents)
        createHazardVent(7, -7, theme.accentGlow);
        createHazardVent(-7, 7, theme.accentGlow);

        // 6. Ambient Particle System (Leaves, Embers, Data rain)
        createWeatherParticles(theme.particles, theme.accentGlow);
    }

    function spawnCollectibleOrb(x, y, z, type, colorHex) {
        const group = new THREE.Group();
        const orbGeo = new THREE.SphereGeometry(0.55, 16, 16);
        const orbMat = new THREE.MeshStandardMaterial({
            color: colorHex,
            emissive: colorHex,
            emissiveIntensity: 0.9,
            roughness: 0.2,
            metalness: 0.7
        });
        const orbMesh = new THREE.Mesh(orbGeo, orbMat);
        group.add(orbMesh);

        // Outer spinning halo ring
        const ringGeo = new THREE.TorusGeometry(0.85, 0.05, 8, 24);
        const ringMat = new THREE.MeshBasicMaterial({ color: colorHex, wireframe: true });
        const ringMesh = new THREE.Mesh(ringGeo, ringMat);
        ringMesh.rotation.x = Math.PI / 3;
        group.add(ringMesh);

        const orbLight = new THREE.PointLight(colorHex, 1.0, 6);
        group.add(orbLight);

        group.position.set(x, y, z);
        scene.add(group);

        collectibleOrbs.push({
            mesh: group,
            type: type,
            baseY: y,
            active: true,
            respawnTimer: 0
        });
    }

    function createHazardVent(x, z, colorHex) {
        const ventGeo = new THREE.CylinderGeometry(1.6, 1.8, 0.2, 16);
        const ventMat = new THREE.MeshStandardMaterial({ color: 0x1e293b, roughness: 0.8 });
        const ventMesh = new THREE.Mesh(ventGeo, ventMat);
        ventMesh.position.set(x, 0.05, z);
        ventMesh.receiveShadow = true;
        scene.add(ventMesh);

        // Center glowing core
        const coreGeo = new THREE.CircleGeometry(1.1, 16);
        const coreMat = new THREE.MeshBasicMaterial({
            color: colorHex,
            transparent: true,
            opacity: 0.65,
            side: THREE.DoubleSide
        });
        const coreMesh = new THREE.Mesh(coreGeo, coreMat);
        coreMesh.rotation.x = -Math.PI / 2;
        coreMesh.position.set(x, 0.16, z);
        scene.add(coreMesh);

        hazardVents.push({
            mesh: ventMesh,
            core: coreMesh,
            x: x, z: z,
            timer: Math.random() * 3,
            erupting: false
        });
    }

    function createWeatherParticles(type, colorHex) {
        const particleCount = 200;
        const geo = new THREE.BufferGeometry();
        const positions = new Float32Array(particleCount * 3);
        const velocities = [];

        for (let i = 0; i < particleCount; i++) {
            positions[i * 3] = (Math.random() - 0.5) * 50;
            positions[i * 3 + 1] = Math.random() * 20;
            positions[i * 3 + 2] = (Math.random() - 0.5) * 50;
            velocities.push({
                vx: (Math.random() - 0.5) * 0.8,
                vy: -0.8 - Math.random() * 1.5,
                vz: (Math.random() - 0.5) * 0.8
            });
        }

        geo.setAttribute('position', new THREE.BufferAttribute(positions, 3));

        const mat = new THREE.PointsMaterial({
            color: colorHex,
            size: type === 'data' ? 0.35 : 0.25,
            transparent: true,
            opacity: 0.7,
            blending: THREE.AdditiveBlending
        });

        const points = new THREE.Points(geo, mat);
        scene.add(points);

        particleSystems.push({
            mesh: points,
            velocities: velocities,
            type: type
        });
    }

    // ==================== 3D HERO CHARACTER ====================

    function buildHero() {
        if (player.mesh) scene.remove(player.mesh);

        const heroGroup = new THREE.Group();

        const armorColor = player.classColor;
        const metalColor = 0x334155;

        // 1. Torso / Chestplate
        const torsoGeo = new THREE.SphereGeometry(0.72, 24, 18);
        const torsoMat = new THREE.MeshStandardMaterial({
            color: armorColor,
            roughness: 0.35,
            metalness: 0.65
        });
        const torso = new THREE.Mesh(torsoGeo, torsoMat);
        torso.position.y = 1.9;
        torso.scale.set(0.82, 1.12, 0.58);
        torso.castShadow = true;
        torso.receiveShadow = true;
        heroGroup.add(torso);

        // Chest Emblem Rune (Glowing core)
        const runeGeo = new THREE.CircleGeometry(0.2, 8);
        const runeMat = new THREE.MeshBasicMaterial({ color: 0xffffff });
        const rune = new THREE.Mesh(runeGeo, runeMat);
        rune.position.set(0, 0.1, 0.36);
        torso.add(rune);

        // 2. Head & Visor
        const headGroup = new THREE.Group();
        headGroup.position.set(0, 1.05, 0);

        const headGeo = new THREE.SphereGeometry(0.48, 24, 18);
        const headMat = new THREE.MeshStandardMaterial({ color: metalColor, roughness: 0.4, metalness: 0.8 });
        const head = new THREE.Mesh(headGeo, headMat);
        head.castShadow = true;
        head.scale.set(0.88, 1.05, 0.88);
        headGroup.add(head);

        // Glowing Cyber/Mage Visor
        const visorGeo = new THREE.BoxGeometry(0.6, 0.18, 0.12);
        const visorMat = new THREE.MeshBasicMaterial({ color: armorColor });
        const visor = new THREE.Mesh(visorGeo, visorMat);
        visor.position.set(0, 0.05, 0.38);
        headGroup.add(visor);

        torso.add(headGroup);

        // 3. Arms
        const armGeo = new THREE.CylinderGeometry(0.19, 0.24, 1.05, 12);
        const armMat = new THREE.MeshStandardMaterial({ color: metalColor, roughness: 0.5, metalness: 0.7 });

        // Left Arm (Shield arm)
        const leftArm = new THREE.Mesh(armGeo, armMat);
        leftArm.position.set(-0.85, 0.1, 0);
        leftArm.castShadow = true;
        torso.add(leftArm);

        // Right Arm (Weapon arm)
        const rightArm = new THREE.Mesh(armGeo, armMat);
        rightArm.position.set(0.85, 0.1, 0);
        rightArm.castShadow = true;
        torso.add(rightArm);

        // 4. Weapons based on Class
        const weaponGroup = new THREE.Group();
        weaponGroup.position.set(0, -0.5, 0.2);

        if (player.heroClass === 'pymancer') {
            // Arcane Magic Staff with floating crystal
            const staffGeo = new THREE.CylinderGeometry(0.08, 0.08, 2.6, 8);
            const staffMat = new THREE.MeshStandardMaterial({ color: 0x581c87, roughness: 0.6 });
            const staff = new THREE.Mesh(staffGeo, staffMat);
            staff.rotation.x = Math.PI / 4;
            weaponGroup.add(staff);

            const gemGeo = new THREE.OctahedronGeometry(0.35, 0);
            const gemMat = new THREE.MeshStandardMaterial({
                color: armorColor,
                emissive: armorColor,
                emissiveIntensity: 1.0,
                roughness: 0.1
            });
            const gem = new THREE.Mesh(gemGeo, gemMat);
            gem.position.set(0, 1.2, -0.9);
            weaponGroup.add(gem);
        } else {
            // Radiant Plasma Blade / Claymore
            const hiltGeo = new THREE.CylinderGeometry(0.08, 0.08, 0.7, 8);
            const hiltMat = new THREE.MeshStandardMaterial({ color: 0x1e293b, metalness: 0.9 });
            const hilt = new THREE.Mesh(hiltGeo, hiltMat);
            hilt.rotation.x = Math.PI / 2;
            weaponGroup.add(hilt);

            const bladeGeo = new THREE.BoxGeometry(0.18, 2.2, 0.08);
            const bladeMat = new THREE.MeshStandardMaterial({
                color: armorColor,
                emissive: armorColor,
                emissiveIntensity: 0.85,
                metalness: 0.9,
                roughness: 0.2
            });
            const blade = new THREE.Mesh(bladeGeo, bladeMat);
            blade.position.set(0, 1.2, 0);
            hilt.add(blade);
        }

        rightArm.add(weaponGroup);
        player.weaponMesh = weaponGroup;

        // 5. Energy Shield on Left Hand
        const shieldGeo = new THREE.CylinderGeometry(0.7, 0.7, 0.1, 6);
        const shieldMat = new THREE.MeshStandardMaterial({
            color: armorColor,
            emissive: armorColor,
            emissiveIntensity: 0.6,
            transparent: true,
            opacity: 0.85,
            metalness: 0.8,
            roughness: 0.2
        });
        const shield = new THREE.Mesh(shieldGeo, shieldMat);
        shield.rotation.z = Math.PI / 2;
        shield.position.set(-0.25, -0.4, 0.2);
        shield.visible = false;
        leftArm.add(shield);
        player.shieldMesh = shield;

        // 6. Legs
        const legGeo = new THREE.CylinderGeometry(0.22, 0.28, 1.15, 12);
        const legMat = new THREE.MeshStandardMaterial({ color: metalColor, roughness: 0.6, metalness: 0.5 });

        const leftLeg = new THREE.Mesh(legGeo, legMat);
        leftLeg.position.set(-0.35, 0.6, 0);
        leftLeg.castShadow = true;
        heroGroup.add(leftLeg);

        const rightLeg = new THREE.Mesh(legGeo, legMat);
        rightLeg.position.set(0.35, 0.6, 0);
        rightLeg.castShadow = true;
        heroGroup.add(rightLeg);

        // Store articulated parts for procedural kinematics
        heroGroup.userData = {
            torso, headGroup, leftArm, rightArm, leftLeg, rightLeg
        };

        // Aura Light attached to hero
        const auraLight = new THREE.PointLight(armorColor, 1.2, 8);
        auraLight.position.set(0, 2, 0);
        heroGroup.add(auraLight);

        // Position in arena
        heroGroup.position.set(player.x, player.y, player.z);
        heroGroup.rotation.y = player.rotation;
        scene.add(heroGroup);

        player.mesh = heroGroup;
        hero = heroGroup;
    }

    // ==================== 3D MONSTER / BOSS ====================

    function buildMonster() {
        if (enemy.mesh) scene.remove(enemy.mesh);

        const monsterGroup = new THREE.Group();
        const isBoss = enemy.isBoss;
        const scale = isBoss ? 2.05 : 1.45;
        const monsterLabel = String(enemy.name || '').toLowerCase();
        let bodyColor = isBoss ? 0x7f1d1d : 0x36516b;
        let eyeColor = 0xff334f;
        let monsterForm = 'beast';
        if (/slime|ooze|blob/.test(monsterLabel)) { bodyColor = 0x65a30d; eyeColor = 0xfef08a; monsterForm = 'slime'; }
        else if (/dragon|drake|wyvern/.test(monsterLabel)) { bodyColor = 0x7c2d12; eyeColor = 0xffb020; monsterForm = 'dragon'; }
        else if (/wolf|hound|beast|fang/.test(monsterLabel)) { bodyColor = 0x475569; eyeColor = 0x38bdf8; monsterForm = 'wolf'; }
        else if (/golem|stone|guardian/.test(monsterLabel)) { bodyColor = 0x78716c; eyeColor = 0x67e8f9; monsterForm = 'golem'; }
        else if (/wraith|ghost|shade|spect/.test(monsterLabel)) { bodyColor = 0x6d28d9; eyeColor = 0xc4b5fd; monsterForm = 'wraith'; }
        else if (/spider|arach/.test(monsterLabel)) { bodyColor = 0x292524; eyeColor = 0xfb7185; monsterForm = 'spider'; }

        // Distinct silhouettes by encounter; smooth forms create a more organic fantasy look.
        let torsoGeo;
        if (monsterForm === 'slime') torsoGeo = new THREE.SphereGeometry(1.15 * scale, 24, 18);
        else if (monsterForm === 'dragon') torsoGeo = new THREE.SphereGeometry(1.1 * scale, 24, 18);
        else if (monsterForm === 'wolf') torsoGeo = new THREE.SphereGeometry(1.1 * scale, 24, 18);
        else if (monsterForm === 'wraith') torsoGeo = new THREE.ConeGeometry(1.1 * scale, 2.8 * scale, 16);
        else torsoGeo = new THREE.DodecahedronGeometry(1.2 * scale, 2);
        const torsoMat = new THREE.MeshStandardMaterial({
            color: bodyColor,
            roughness: 0.65,
            metalness: 0.4
        });
        const torso = new THREE.Mesh(torsoGeo, torsoMat);
        torso.position.y = (monsterForm === 'slime' ? 1.15 : 1.8) * scale;
        if (monsterForm === 'slime') torso.scale.set(1.0, 0.78, 0.9);
        if (monsterForm === 'wolf') torso.scale.set(1.2, 0.8, 0.75);
        if (monsterForm === 'wraith') { torso.material.transparent = true; torso.material.opacity = 0.82; }
        torso.castShadow = true;
        torso.receiveShadow = true;
        monsterGroup.add(torso);

        // 2. Monster Head & Glowing Horns / Eyes
        const headGeo = new THREE.BoxGeometry(1.1 * scale, 1.0 * scale, 1.2 * scale);
        const headMat = new THREE.MeshStandardMaterial({ color: 0x1e1b4b, roughness: 0.5 });
        const head = new THREE.Mesh(headGeo, headMat);
        head.position.set(0, 1.2 * scale, 0.6 * scale);
        head.castShadow = true;
        torso.add(head);

        // Glowing red eyes
        for (let side of [-1, 1]) {
            const eyeGeo = new THREE.SphereGeometry(0.18 * scale, 8, 8);
            const eyeMat = new THREE.MeshBasicMaterial({ color: eyeColor });
            const eye = new THREE.Mesh(eyeGeo, eyeMat);
            eye.position.set(side * 0.35 * scale, 0.15 * scale, 0.62 * scale);
            head.add(eye);
        }

        // Horns / Spikes
        for (let side of [-1, 1]) {
            const hornGeo = new THREE.ConeGeometry(0.3 * scale, 1.1 * scale, 6);
            const hornMat = new THREE.MeshStandardMaterial({ color: 0x0f172a, roughness: 0.3 });
            const horn = new THREE.Mesh(hornGeo, hornMat);
            horn.position.set(side * 0.55 * scale, 0.8 * scale, 0);
            horn.rotation.z = side * -0.4;
            head.add(horn);
        }

        // 3. Claws / Arms
        const armGeo = new THREE.BoxGeometry(0.6 * scale, 1.6 * scale, 0.6 * scale);
        const armMat = new THREE.MeshStandardMaterial({ color: 0x1e293b, roughness: 0.5 });

        const leftArm = new THREE.Mesh(armGeo, armMat);
        leftArm.position.set(-1.4 * scale, 0, 0.3 * scale);
        leftArm.castShadow = true;
        torso.add(leftArm);

        const rightArm = new THREE.Mesh(armGeo, armMat);
        rightArm.position.set(1.4 * scale, 0, 0.3 * scale);
        rightArm.castShadow = true;
        torso.add(rightArm);

        // Spikes on shoulders
        for (let side of [-1, 1]) {
            const spikeGeo = new THREE.ConeGeometry(0.35 * scale, 0.9 * scale, 5);
            const spikeMat = new THREE.MeshStandardMaterial({ color: 0xd97706, roughness: 0.2 });
            const spike = new THREE.Mesh(spikeGeo, spikeMat);
            spike.position.set(side * 1.5 * scale, 0.8 * scale, 0);
            torso.add(spike);
        }

        // 4. Heavy Stomp Legs
        const legGeo = new THREE.CylinderGeometry(0.5 * scale, 0.7 * scale, 1.4 * scale, 8);
        const legMat = new THREE.MeshStandardMaterial({ color: 0x111827, roughness: 0.7 });

        const leftLeg = new THREE.Mesh(legGeo, legMat);
        leftLeg.position.set(-0.7 * scale, 0.7 * scale, 0);
        leftLeg.castShadow = true;
        monsterGroup.add(leftLeg);

        const rightLeg = new THREE.Mesh(legGeo, legMat);
        rightLeg.position.set(0.7 * scale, 0.7 * scale, 0);
        rightLeg.castShadow = true;
        monsterGroup.add(rightLeg);

        // Boss Crown or Fiery Core
        if (isBoss) {
            const crownGeo = new THREE.CylinderGeometry(0.65 * scale, 0.45 * scale, 0.4 * scale, 6);
            const crownMat = new THREE.MeshStandardMaterial({
                color: 0xf59e0b,
                metalness: 0.9,
                roughness: 0.1,
                emissive: 0xd97706,
                emissiveIntensity: 0.4
            });
            const crown = new THREE.Mesh(crownGeo, crownMat);
            crown.position.set(0, 0.8 * scale, 0);
            head.add(crown);

            const bossLight = new THREE.PointLight(0xef4444, 2.5, 14);
            bossLight.position.set(0, 2.5 * scale, 0);
            monsterGroup.add(bossLight);
        }

        // Signature anatomy for each enemy family (all built locally; no external model download required).
        if (monsterForm === 'dragon') {
            for (const side of [-1, 1]) {
                const wing = new THREE.Mesh(new THREE.ConeGeometry(0.9 * scale, 2.0 * scale, 5), new THREE.MeshStandardMaterial({ color: 0x451a03, roughness: 0.78, side: THREE.DoubleSide }));
                wing.position.set(side * 1.45 * scale, 2.25 * scale, -0.25 * scale); wing.rotation.z = side * -0.8; wing.rotation.x = Math.PI / 2.8; wing.castShadow = true; monsterGroup.add(wing);
            }
            const tail = new THREE.Mesh(new THREE.ConeGeometry(0.38 * scale, 1.8 * scale, 8), new THREE.MeshStandardMaterial({ color: bodyColor, roughness: 0.8 }));
            tail.position.set(0, 1.15 * scale, -1.45 * scale); tail.rotation.x = Math.PI / 2.3; monsterGroup.add(tail);
        } else if (monsterForm === 'slime') {
            const crest = new THREE.Mesh(new THREE.SphereGeometry(0.22 * scale, 12, 10), new THREE.MeshStandardMaterial({ color: 0xd9f99d, emissive: 0x365314, emissiveIntensity: 0.25 }));
            crest.position.set(0, 2.0 * scale, 0.1 * scale); monsterGroup.add(crest);
        } else if (monsterForm === 'spider') {
            for (let side of [-1, 1]) for (let row = 0; row < 2; row++) {
                const leg = new THREE.Mesh(new THREE.CylinderGeometry(0.09 * scale, 0.13 * scale, 1.8 * scale, 8), new THREE.MeshStandardMaterial({ color: 0x1c1917, roughness: 0.65 }));
                leg.position.set(side * (1.15 + row * 0.2) * scale, 1.15 * scale, (row ? -0.55 : 0.55) * scale); leg.rotation.z = side * -0.85; leg.rotation.x = row ? -0.4 : 0.4; leg.castShadow = true; monsterGroup.add(leg);
            }
        }
        monsterGroup.userData = { torso, head, leftArm, rightArm, leftLeg, rightLeg, scale, monsterForm };

        monsterGroup.position.set(enemy.x, enemy.y, enemy.z);
        scene.add(monsterGroup);

        enemy.mesh = monsterGroup;
        monster = monsterGroup;
    }

    // ==================== INPUT CONTROLS & LISTENERS ====================

    function setupInputHandlers() {
        window.addEventListener('keydown', (e) => {
            const k = e.key.toLowerCase();
            if (k === 'w' || k === 'arrowup') keys.w = true;
            if (k === 's' || k === 'arrowdown') keys.s = true;
            if (k === 'a' || k === 'arrowleft') keys.a = true;
            if (k === 'd' || k === 'arrowright') keys.d = true;
            if (k === 'shift') keys.shift = true;
            if (k === ' ' || k === 'spacebar') {
                e.preventDefault();
                keys.space = true;
                heroJump();
            }
            if (k === 'q') heroDodge();
            if (k === 'e') heroBlockStart();
            if (k === 'j') heroAttack();
            if (k === 'k') heroSkill();
            if (k === 'v') cycleCameraMode();
        });

        window.addEventListener('keyup', (e) => {
            const k = e.key.toLowerCase();
            if (k === 'w' || k === 'arrowup') keys.w = false;
            if (k === 's' || k === 'arrowdown') keys.s = false;
            if (k === 'a' || k === 'arrowleft') keys.a = false;
            if (k === 'd' || k === 'arrowright') keys.d = false;
            if (k === 'shift') keys.shift = false;
            if (k === ' ' || k === 'spacebar') keys.space = false;
            if (k === 'e') heroBlockEnd();
        });

        // Mouse Controls on 3D Viewport
        container.addEventListener('mousedown', (e) => {
            if (e.button === 0) {
                // Left Click: Strike / Combo
                isMouseDown = true;
                prevMouseX = e.clientX;
                prevMouseY = e.clientY;
                heroAttack();
            } else if (e.button === 2) {
                // Right Click: Arcane Skill
                e.preventDefault();
                heroSkill();
            }
        });

        container.addEventListener('contextmenu', (e) => e.preventDefault());

        window.addEventListener('mouseup', () => {
            isMouseDown = false;
        });

        container.addEventListener('mousemove', (e) => {
            if (isMouseDown) {
                const deltaX = e.clientX - prevMouseX;
                const deltaY = e.clientY - prevMouseY;
                cameraOrbit.yaw -= deltaX * 0.007;
                cameraOrbit.pitch = Math.max(0.08, Math.min(1.2, cameraOrbit.pitch + deltaY * 0.005));
                prevMouseX = e.clientX;
                prevMouseY = e.clientY;
            }
        });

        container.addEventListener('wheel', (e) => {
            cameraOrbit.distance = Math.max(8, Math.min(28, cameraOrbit.distance + e.deltaY * 0.02));
        });
    }

    // ==================== HERO ACTIONS & COMBAT ====================

    function heroJump() {
        if (player.isGrounded && !player.isDodging) {
            player.vy = 10.5;
            player.isGrounded = false;
            spawnDustParticles(player.x, player.y, player.z, 0x94a3b8);
        }
    }

    function heroDodge() {
        if (player.isDodging || player.dodgeCooldown > 0 || player.stamina < 20) return;

        player.isDodging = true;
        player.invulnerable = true;
        player.dodgeTimer = 0.45;
        player.dodgeCooldown = 0.9;
        player.stamina = Math.max(0, player.stamina - 20);

        // Boost velocity in moving direction or backward
        const moveDir = getHeroMovementVector();
        const dir = moveDir.lengthSq() > 0 ? moveDir.normalize() : new THREE.Vector3(0, 0, 1).applyAxisAngle(new THREE.Vector3(0, 1, 0), player.rotation);

        player.vx = dir.x * 24;
        player.vz = dir.z * 24;

        spawnGhostTrail();
        if (typeof SoundEngine !== 'undefined') SoundEngine.playClick();
        updateHUD();
    }

    function heroBlockStart() {
        if (!player.isBlocking && player.stamina > 10) {
            player.isBlocking = true;
            if (player.shieldMesh) player.shieldMesh.visible = true;
        }
    }

    function heroBlockEnd() {
        player.isBlocking = false;
        if (player.shieldMesh) player.shieldMesh.visible = false;
    }

    function heroAttack(damageOverride = null, weaponName = null) {
        if (pythonActionMode && !pythonActionExecuting) return;
        if (player.isAttacking || player.attackCooldown > 0 || player.isDodging) return;

        player.isAttacking = true;
        player.attackCooldown = 0.32;
        player.comboStep = (player.comboStep % 3) + 1;
        player.comboTimer = 0.6;

        // Face towards monster
        const dx = enemy.x - player.x;
        const dz = enemy.z - player.z;
        player.rotation = Math.atan2(dx, dz);

        // Swing Weapon Animation in rig
        animateSlashCombo(player.comboStep);

        // Check weapon collision with monster
        const dist = Math.sqrt(dx * dx + dz * dz);
        const hitRange = enemy.isBoss ? 4.8 : 3.6;

        if (dist <= hitRange) {
            // Hit Enemy!
            const isCrit = player.comboStep === 3 || Math.random() < 0.2;
            const baseDamage = damageOverride != null ? Number(damageOverride) : (18 + player.comboStep * 8);
            const damage = Math.round(baseDamage * (isCrit ? 1.8 : 1.0));

            damageMonster(damage, isCrit);
            spawnHitSparks(enemy.x, enemy.y + 1.5, enemy.z, isCrit ? 0xf59e0b : 0xef4444);

            // Combo counter
            player.comboCount++;
            player.comboResetTimer = 2.5;
            showComboBadge(player.comboCount);

            // Audio & Screen shake
            screenShake3D(isCrit ? 0.35 : 0.18);
            if (typeof SoundEngine !== 'undefined') SoundEngine.playCorrect();
        } else {
            // Whoosh miss
            spawnSlashTrail(player.x + Math.sin(player.rotation) * 1.5, player.y + 1.6, player.z + Math.cos(player.rotation) * 1.5);
        }

        setTimeout(() => {
            player.isAttacking = false;
        }, 320);
    }

    function heroSkill(abilityName = null, damageOverride = null) {
        if (pythonActionMode && !pythonActionExecuting) return;
        if (player.skillCooldown > 0 || player.mana < 25 || player.isDodging) return;

        player.skillCooldown = 1.4;
        player.mana = Math.max(0, player.mana - 25);

        // Launch Arcane 3D Projectile
        const startX = player.x;
        const startY = player.y + 1.8;
        const startZ = player.z;

        const dx = enemy.x - startX;
        const dz = enemy.z - startZ;
        const len = Math.sqrt(dx * dx + dz * dz) || 1;
        const vx = (dx / len) * 22;
        const vz = (dz / len) * 22;

        // Visual Projectile Mesh
        const pGeo = new THREE.SphereGeometry(0.5, 12, 12);
        const pMat = new THREE.MeshStandardMaterial({
            color: player.classColor,
            emissive: player.classColor,
            emissiveIntensity: 1.2,
            roughness: 0.1
        });
        const pMesh = new THREE.Mesh(pGeo, pMat);
        pMesh.position.set(startX, startY, startZ);

        const pLight = new THREE.PointLight(player.classColor, 2.0, 8);
        pMesh.add(pLight);
        scene.add(pMesh);

        activeProjectiles.push({
            mesh: pMesh,
            vx: vx, vy: 0.2, vz: vz,
            life: 2.5,
            isHero: true,
            damage: damageOverride != null ? Number(damageOverride) : 38,
            color: player.classColor
        });

        // Hero casting recoil
        player.rotation = Math.atan2(dx, dz);
        player.vx = -(dx / len) * 4;
        player.vz = -(dz / len) * 4;

        updateHUD();
    }

    // ==================== MONSTER AI & ATTACKS ====================

    function updateMonsterAI(delta) {
        if (enemy.health <= 0 || enemy.state === 'dead') return;

        const dx = player.x - enemy.x;
        const dz = player.z - enemy.z;
        const dist = Math.sqrt(dx * dx + dz * dz);

        // Boss rotation to face hero
        const targetRot = Math.atan2(dx, dz);
        enemy.rotation += (targetRot - enemy.rotation) * 0.1;

        if (enemy.staggerTimer > 0) {
            enemy.staggerTimer -= delta;
            return;
        }

        // State Machine
        enemy.attackCooldown -= delta;

        if (enemy.state === 'idle') {
            if (dist < 22) enemy.state = 'chase';
        } else if (enemy.state === 'chase') {
            const attackRange = enemy.isBoss ? 4.5 : 3.2;

            if (dist > attackRange) {
                // Move towards player
                const speed = enemy.enraged ? 8.5 : 5.8;
                enemy.vx = (dx / dist) * speed;
                enemy.vz = (dz / dist) * speed;
                enemy.walkCycle += delta * 9;
            } else {
                enemy.vx = 0;
                enemy.vz = 0;
                if (enemy.attackCooldown <= 0) {
                    // Begin Attack Windup with Telegraphed Danger Zone!
                    enemy.state = 'windup';
                    enemy.stateTimer = enemy.enraged ? 0.45 : 0.75;
                    createTelegraphMarker(enemy.x, enemy.z, attackRange + 1.2, enemy.stateTimer);
                }
            }
        } else if (enemy.state === 'windup') {
            enemy.stateTimer -= delta;
            // Visual windup: lift arms & glow red
            if (enemy.mesh && enemy.mesh.userData) {
                const arms = [enemy.mesh.userData.leftArm, enemy.mesh.userData.rightArm];
                arms.forEach(a => { if (a) a.rotation.x = -Math.PI * 0.4; });
            }

            if (enemy.stateTimer <= 0) {
                // Execute attack!
                executeMonsterAttack();
            }
        }
    }

    function createTelegraphMarker(x, z, radius, duration) {
        const ringGeo = new THREE.RingGeometry(0.1, radius, 32);
        const ringMat = new THREE.MeshBasicMaterial({
            color: 0xef4444,
            side: THREE.DoubleSide,
            transparent: true,
            opacity: 0.65
        });
        const ringMesh = new THREE.Mesh(ringGeo, ringMat);
        ringMesh.rotation.x = -Math.PI / 2;
        ringMesh.position.set(x, 0.08, z);
        scene.add(ringMesh);

        telegraphMeshes.push({
            mesh: ringMesh,
            timer: duration,
            maxTime: duration,
            radius: radius
        });
    }

    function executeMonsterAttack() {
        enemy.state = 'idle';
        enemy.attackCooldown = enemy.enraged ? 1.4 : 2.2;

        const dx = player.x - enemy.x;
        const dz = player.z - enemy.z;
        const dist = Math.sqrt(dx * dx + dz * dz);
        const hitRadius = enemy.isBoss ? 5.2 : 4.0;

        // Ground Smash Impact VFX
        spawnDustParticles(enemy.x + Math.sin(enemy.rotation) * 2, 0.2, enemy.z + Math.cos(enemy.rotation) * 2, 0xef4444);
        screenShake3D(enemy.isBoss ? 0.4 : 0.22);

        if (dist <= hitRadius) {
            if (player.invulnerable || player.isDodging) {
                // Dodged!
                showCombatText('💨 DODGED!', 0x38bdf8);
            } else if (player.isBlocking) {
                // Blocked!
                const blockDmg = Math.round(18 * 0.2);
                damagePlayer(blockDmg);
                showCombatText('🛡️ BLOCKED -' + blockDmg, 0xfacc15);
                spawnHitSparks(player.x, player.y + 1.5, player.z, 0xfacc15);
                player.stamina = Math.max(0, player.stamina - 15);
            } else {
                // Direct Hit!
                const rawDmg = enemy.isBoss ? 28 : 18;
                damagePlayer(rawDmg);
                showCombatText('💢 -' + rawDmg, 0xef4444);
                spawnHitSparks(player.x, player.y + 1.5, player.z, 0xef4444);
                // Knockback
                player.vx = (dx / dist) * 12;
                player.vz = (dz / dist) * 12;
            }
        }
    }

    // ==================== PYTHON -> 3D GAMEPLAY BRIDGE ====================

    function wait(ms) {
        return new Promise(resolve => setTimeout(resolve, ms));
    }

    function updatePythonExecution(action, status) {
        if (typeof window.onPythonActionUpdate === 'function') {
            window.onPythonActionUpdate(action, status);
        }
    }

    function animatePythonMove(direction, distance) {
        return new Promise(resolve => {
            const d = Math.max(0, Math.min(Number(distance) || 0, 10));
            const forward = { x: Math.sin(player.rotation), z: Math.cos(player.rotation) };
            let dx = 0, dz = 0;
            if (direction === 'forward') { dx = forward.x; dz = forward.z; }
            else if (direction === 'backward') { dx = -forward.x; dz = -forward.z; }
            else if (direction === 'left') { dx = Math.cos(player.rotation); dz = -Math.sin(player.rotation); }
            else if (direction === 'right') { dx = -Math.cos(player.rotation); dz = Math.sin(player.rotation); }
            else { dx = forward.x; dz = forward.z; }

            const duration = Math.max(180, Math.min(1200, d / Math.max(player.speed, 1) * 1000));
            player.vx = dx * player.speed;
            player.vz = dz * player.speed;
            player.rotation = Math.atan2(dx, dz);
            setTimeout(() => {
                player.vx = 0;
                player.vz = 0;
                resolve();
            }, duration);
        });
    }

    async function executePythonActions(actions) {
        if (!Array.isArray(actions) || !actions.length) return;
        pythonActionExecuting = true;
        try {
            for (const action of actions.slice(0, 40)) {
                updatePythonExecution(action, 'executing');
                const type = action.type;
                if (type === 'move') {
                    showCombatText('→ MOVE ' + String(action.direction).toUpperCase(), 0x38bdf8);
                    await animatePythonMove(String(action.direction), Number(action.distance));
                } else if (type === 'attack') {
                    showCombatText('⚔️ ' + (action.weapon || 'ATTACK'), 0xf59e0b);
                    heroAttack(Number(action.damage) || 30, action.weapon);
                    await wait(650);
                } else if (type === 'weapon') {
                    showCombatText('🗡️ EQUIP ' + String(action.weapon).toUpperCase(), 0x22d3ee);
                    await wait(500);
                } else if (type === 'ability') {
                    showCombatText('⚡ ' + String(action.ability).toUpperCase(), 0xa855f7);
                    heroSkill(action.ability, Number(action.damage) || 40);
                    await wait(900);
                } else if (type === 'defend') {
                    heroBlockStart();
                    showCombatText('🛡️ PYTHON SHIELD', 0x60a5fa);
                    await wait(650);
                    heroBlockEnd();
                } else if (type === 'dodge') {
                    heroDodge();
                    await wait(700);
                } else if (type === 'heal') {
                    heroHealVisual(Number(action.amount) || 25);
                    await wait(600);
                } else if (type === 'environment') {
                    showCombatText('◈ ' + String(action.label || action.action).toUpperCase(), 0x22c55e);
                    screenShake3D(0.18);
                    await wait(650);
                } else if (type === 'scan') {
                    showCombatText('◉ MONSTER SCANNED', 0x38bdf8);
                    await wait(450);
                }
                updatePythonExecution(action, 'complete');
                await wait(180);
            }
        } finally {
            pythonActionExecuting = false;
            player.vx = 0;
            player.vz = 0;
        }
    }

    function heroHealVisual(amount) {
        player.health = Math.min(player.maxHealth, player.health + Math.max(1, Number(amount) || 25));
        if (player.mesh) {
            spawnDustParticles(player.x, player.y + 1.2, player.z, 0x22c55e);
        }
        showCombatText('❤️ +' + amount + ' HP', 0x22c55e);
        updateHUD();
    }

    function damageMonster(amount, isCrit) {
        enemy.health = Math.max(0, enemy.health - amount);
        showCombatText((isCrit ? '💥 CRIT ' : '⚔️ ') + amount, isCrit ? 0xf59e0b : 0xffffff);

        // Flash monster material white/red
        if (enemy.mesh && enemy.mesh.userData && enemy.mesh.userData.torso) {
            const origColor = enemy.mesh.userData.torso.material.color.getHex();
            enemy.mesh.userData.torso.material.color.setHex(0xffffff);
            setTimeout(() => {
                if (enemy.mesh && enemy.mesh.userData) {
                    enemy.mesh.userData.torso.material.color.setHex(origColor);
                }
            }, 120);
        }

        // Stagger
        enemy.staggerTimer = 0.25;
        const dx = enemy.x - player.x;
        const dz = enemy.z - player.z;
        const len = Math.sqrt(dx * dx + dz * dz) || 1;
        enemy.vx = (dx / len) * 4;
        enemy.vz = (dz / len) * 4;

        // Phase 2 Enrage check
        if (!enemy.enraged && enemy.health <= enemy.maxHealth * 0.5) {
            enemy.enraged = true;
            showCombatText('🔥 ENRAGED PHASE 2!', 0xef4444);
            screenShake3D(0.5);
            spawnDustParticles(enemy.x, enemy.y, enemy.z, 0xef4444);
        }

        updateHUD();

        // Check Defeat
        if (enemy.health <= 0) {
            defeatMonster();
        }
    }

    function damagePlayer(amount) {
        player.health = Math.max(0, player.health - amount);
        updateHUD();

        if (player.health <= 0) {
            // Auto revive to 20 hp
            player.health = 20;
            showCombatText('❤️ REVIVED!', 0x22c55e);
            updateHUD();
        }
    }

    function defeatMonster() {
        enemy.state = 'dead';
        showCombatText('👑 BOSS DEFEATED!', 0xf59e0b);

        // Explode into gold and gems in 3D
        for (let i = 0; i < 30; i++) {
            spawnDustParticles(enemy.x + (Math.random() - 0.5) * 4, 1 + Math.random() * 2, enemy.z + (Math.random() - 0.5) * 4, 0xf59e0b);
        }

        // Sink monster mesh
        if (enemy.mesh) {
            const sinkInterval = setInterval(() => {
                enemy.mesh.position.y -= 0.1;
                if (enemy.mesh.position.y < -5) {
                    clearInterval(sinkInterval);
                    scene.remove(enemy.mesh);
                }
            }, 50);
        }

        // Python-controlled battles are finalized by the server response.
        // Never auto-submit/auto-victory from a 3D click or collision.
        if (!pythonActionMode && window.onMonster3DDefeated) {
            window.onMonster3DDefeated();
        }
    }

    // ==================== PYTHON ULTIMATE SPELL VFX ====================

    function triggerUltimateSpell(damage, isCrit) {
        // Dramatic cinematic camera switch
        const origCamMode = cameraMode;
        cameraMode = 'cinematic';

        // 1. Hero floats & summons spell matrix
        player.vy = 8;
        player.isGrounded = false;

        const runeGeo = new THREE.RingGeometry(0.5, 4.5, 32);
        const runeMat = new THREE.MeshBasicMaterial({
            color: player.classColor,
            side: THREE.DoubleSide,
            transparent: true,
            opacity: 0.9
        });
        const spellMatrix = new THREE.Mesh(runeGeo, runeMat);
        spellMatrix.rotation.x = -Math.PI / 2;
        spellMatrix.position.set(enemy.x, 0.1, enemy.z);
        scene.add(spellMatrix);

        // 2. Summon giant celestial meteor / lightning from sky
        const meteorGeo = new THREE.SphereGeometry(2.5, 16, 16);
        const meteorMat = new THREE.MeshStandardMaterial({
            color: 0xf59e0b,
            emissive: 0xef4444,
            emissiveIntensity: 1.5,
            roughness: 0.2
        });
        const meteor = new THREE.Mesh(meteorGeo, meteorMat);
        meteor.position.set(enemy.x + 10, 45, enemy.z + 10);
        scene.add(meteor);

        const meteorLight = new THREE.PointLight(0xf59e0b, 5, 40);
        meteor.add(meteorLight);

        let fallProgress = 0;
        const fallInterval = setInterval(() => {
            fallProgress += 0.05;
            meteor.position.x = (enemy.x + 10) * (1 - fallProgress) + enemy.x * fallProgress;
            meteor.position.y = 45 * (1 - fallProgress) + 1 * fallProgress;
            meteor.position.z = (enemy.z + 10) * (1 - fallProgress) + enemy.z * fallProgress;
            spellMatrix.rotation.z += 0.1;

            if (fallProgress >= 1.0) {
                clearInterval(fallInterval);
                scene.remove(meteor);
                scene.remove(spellMatrix);

                // MASSIVE EXPLOSION IMPACT
                screenShake3D(0.85);
                spawnHitSparks(enemy.x, 2, enemy.z, 0xf59e0b);
                spawnDustParticles(enemy.x, 0.5, enemy.z, 0xef4444);

                damageMonster(damage || 120, isCrit || true);

                setTimeout(() => {
                    cameraMode = origCamMode;
                }, 1200);
            }
        }, 25);
    }

    // ==================== PROCEDURAL ANIMATIONS & PARTICLES ====================

    function animateSlashCombo(step) {
        if (!player.mesh || !player.mesh.userData) return;
        const { rightArm } = player.mesh.userData;
        if (!rightArm) return;

        if (step === 1) {
            // Horizontal slash
            rightArm.rotation.z = -Math.PI * 0.4;
            rightArm.rotation.x = Math.PI * 0.3;
        } else if (step === 2) {
            // Uppercut slash
            rightArm.rotation.z = Math.PI * 0.4;
            rightArm.rotation.x = -Math.PI * 0.4;
        } else {
            // 360 Spin strike
            player.mesh.rotation.y += Math.PI * 2;
            rightArm.rotation.z = -Math.PI * 0.5;
        }

        setTimeout(() => {
            if (rightArm) {
                rightArm.rotation.set(0, 0, 0);
            }
        }, 220);
    }

    function spawnHitSparks(x, y, z, colorHex) {
        for (let i = 0; i < 16; i++) {
            const sparkGeo = new THREE.BoxGeometry(0.12, 0.12, 0.12);
            const sparkMat = new THREE.MeshBasicMaterial({ color: colorHex });
            const spark = new THREE.Mesh(sparkGeo, sparkMat);
            spark.position.set(x, y, z);
            scene.add(spark);

            const vx = (Math.random() - 0.5) * 12;
            const vy = 3 + Math.random() * 8;
            const vz = (Math.random() - 0.5) * 12;

            activeProjectiles.push({
                mesh: spark,
                vx: vx, vy: vy, vz: vz,
                life: 0.35,
                isParticle: true
            });
        }
    }

    function spawnDustParticles(x, y, z, colorHex) {
        for (let i = 0; i < 12; i++) {
            const pGeo = new THREE.SphereGeometry(0.25, 6, 6);
            const pMat = new THREE.MeshBasicMaterial({ color: colorHex, transparent: true, opacity: 0.6 });
            const p = new THREE.Mesh(pGeo, pMat);
            p.position.set(x + (Math.random() - 0.5), y, z + (Math.random() - 0.5));
            scene.add(p);

            activeProjectiles.push({
                mesh: p,
                vx: (Math.random() - 0.5) * 5,
                vy: 1 + Math.random() * 3,
                vz: (Math.random() - 0.5) * 5,
                life: 0.45,
                isParticle: true
            });
        }
    }

    function spawnSlashTrail(x, y, z) {
        const arcGeo = new THREE.TorusGeometry(1.2, 0.08, 6, 16, Math.PI);
        const arcMat = new THREE.MeshBasicMaterial({ color: player.classColor, transparent: true, opacity: 0.8 });
        const arc = new THREE.Mesh(arcGeo, arcMat);
        arc.position.set(x, y, z);
        arc.rotation.y = player.rotation;
        scene.add(arc);
        setTimeout(() => scene.remove(arc), 140);
    }

    function spawnGhostTrail() {
        if (!player.mesh) return;
        const ghostGeo = new THREE.BoxGeometry(1.1, 1.8, 0.7);
        const ghostMat = new THREE.MeshBasicMaterial({
            color: player.classColor,
            transparent: true,
            opacity: 0.45
        });
        const ghost = new THREE.Mesh(ghostGeo, ghostMat);
        ghost.position.copy(player.mesh.position);
        ghost.rotation.copy(player.mesh.rotation);
        scene.add(ghost);

        const fade = setInterval(() => {
            ghostMat.opacity -= 0.08;
            if (ghostMat.opacity <= 0) {
                clearInterval(fade);
                scene.remove(ghost);
            }
        }, 40);
    }

    // ==================== SCREEN SHAKE & CAMERA ====================

    let shakeAmount = 0;

    function screenShake3D(amount) {
        shakeAmount = Math.max(shakeAmount, amount);
    }

    function cycleCameraMode() {
        const modes = ['follow', 'iso', 'cinematic'];
        const nextIdx = (modes.indexOf(cameraMode) + 1) % modes.length;
        cameraMode = modes[nextIdx];
        showCombatText('🎥 Camera: ' + cameraMode.toUpperCase(), 0x38bdf8);
    }

    function setBiome(biomeKey) {
        if (BIOMES[biomeKey]) {
            setupEnvironment(biomeKey);
            showCombatText('🗺️ Arena: ' + BIOMES[biomeKey].name, BIOMES[biomeKey].accentGlow);
            document.querySelectorAll('.btn-biome').forEach(b => {
                b.classList.toggle('active', b.dataset.biome === biomeKey);
            });
        }
    }

    function getHeroMovementVector() {
        if (pythonActionMode && !pythonActionExecuting) return new THREE.Vector3(0, 0, 0);
        const moveVec = new THREE.Vector3(0, 0, 0);
        if (keys.w) moveVec.z -= 1;
        if (keys.s) moveVec.z += 1;
        if (keys.a) moveVec.x -= 1;
        if (keys.d) moveVec.x += 1;

        if (moveVec.lengthSq() > 0) {
            moveVec.normalize();
            // Align movement with camera yaw
            moveVec.applyAxisAngle(new THREE.Vector3(0, 1, 0), cameraOrbit.yaw);
        }
        return moveVec;
    }

    // ==================== MAIN UPDATE & RENDER LOOP ====================

    function animate() {
        requestAnimationFrame(animate);
        if (isPaused || !initialized) return;

        const delta = Math.min(clock.getDelta(), 0.1);

        // 1. Hero Physics & Movement
        const moveVec = getHeroMovementVector();
        const currentSpeed = (keys.shift && player.stamina > 5) ? player.speed * 1.55 : player.speed;

        if (keys.shift && moveVec.lengthSq() > 0 && player.stamina > 0) {
            player.stamina = Math.max(0, player.stamina - delta * 15);
        } else {
            player.stamina = Math.min(player.maxStamina, player.stamina + delta * 20);
        }
        player.mana = Math.min(player.maxMana, player.mana + delta * 8);

        if (!player.isDodging && !player.isBlocking) {
            if (moveVec.lengthSq() > 0) {
                player.vx = moveVec.x * currentSpeed;
                player.vz = moveVec.z * currentSpeed;

                // Smooth rotation towards movement direction
                const targetRot = Math.atan2(moveVec.x, moveVec.z);
                let diff = targetRot - player.rotation;
                while (diff < -Math.PI) diff += Math.PI * 2;
                while (diff > Math.PI) diff -= Math.PI * 2;
                player.rotation += diff * 0.2;

                player.runCycle += delta * (keys.shift ? 16 : 10);
            } else {
                player.vx *= 0.75;
                player.vz *= 0.75;
            }
        }

        // Apply gravity & jumping
        if (!player.isGrounded) {
            player.vy -= 28 * delta;
        }

        player.x += player.vx * delta;
        player.y += player.vy * delta;
        player.z += player.vz * delta;

        // Ground constraint
        if (player.y <= 0) {
            player.y = 0;
            player.vy = 0;
            player.isGrounded = true;
        }

        // Arena Boundaries (Diameter 21.5 radius constraint)
        const distFromCenter = Math.sqrt(player.x * player.x + player.z * player.z);
        if (distFromCenter > 21.5) {
            player.x = (player.x / distFromCenter) * 21.5;
            player.z = (player.z / distFromCenter) * 21.5;
        }

        // Update Dodge timer
        if (player.isDodging) {
            player.dodgeTimer -= delta;
            if (player.dodgeTimer <= 0) {
                player.isDodging = false;
                player.invulnerable = false;
            }
        }
        if (player.dodgeCooldown > 0) player.dodgeCooldown -= delta;
        if (player.attackCooldown > 0) player.attackCooldown -= delta;
        if (player.skillCooldown > 0) player.skillCooldown -= delta;
        if (player.comboResetTimer > 0) {
            player.comboResetTimer -= delta;
            if (player.comboResetTimer <= 0) {
                player.comboCount = 0;
                hideComboBadge();
            }
        }

        // Update Hero Procedural Rig
        if (player.mesh) {
            player.mesh.position.set(player.x, player.y, player.z);
            player.mesh.rotation.y = player.rotation;

            // Leg & Arm swinging procedural animation
            const { leftLeg, rightLeg, leftArm, rightArm, torso } = player.mesh.userData;
            if (moveVec.lengthSq() > 0 && player.isGrounded) {
                const swing = Math.sin(player.runCycle) * 0.7;
                if (leftLeg) leftLeg.rotation.x = swing;
                if (rightLeg) rightLeg.rotation.x = -swing;
                if (!player.isAttacking) {
                    if (leftArm) leftArm.rotation.x = -swing * 0.6;
                    if (rightArm) rightArm.rotation.x = swing * 0.6;
                }
                if (torso) torso.position.y = 1.9 + Math.abs(Math.sin(player.runCycle * 2)) * 0.12;
            } else {
                if (leftLeg) leftLeg.rotation.x = 0;
                if (rightLeg) rightLeg.rotation.x = 0;
                if (torso) torso.position.y = 1.9;
        torso.scale.set(0.82, 1.12, 0.58);
            }
        }

        // 2. Monster Movement & AI Update
        updateMonsterAI(delta);
        enemy.x += enemy.vx * delta;
        enemy.z += enemy.vz * delta;

        // Monster Boundary
        const mDist = Math.sqrt(enemy.x * enemy.x + enemy.z * enemy.z);
        if (mDist > 21.5) {
            enemy.x = (enemy.x / mDist) * 21.5;
            enemy.z = (enemy.z / mDist) * 21.5;
        }

        if (enemy.mesh) {
            enemy.mesh.position.set(enemy.x, enemy.y, enemy.z);
            enemy.mesh.rotation.y = enemy.rotation;

            // Stomp walk cycle
            if (enemy.state === 'chase' && enemy.mesh.userData) {
                const { leftLeg, rightLeg } = enemy.mesh.userData;
                const mSwing = Math.sin(enemy.walkCycle) * 0.45;
                if (leftLeg) leftLeg.rotation.x = mSwing;
                if (rightLeg) rightLeg.rotation.x = -mSwing;
            }
        }

        // 3. Dynamic Moving Platforms
        const time = clock.getElapsedTime();
        movingPlatforms.forEach(mp => {
            mp.mesh.position.y = mp.baseY + Math.sin(time * mp.speed + mp.offset) * 1.5;
        });

        // 4. Collectible Orbs Hover & Pickups
        collectibleOrbs.forEach(orb => {
            if (orb.active) {
                orb.mesh.position.y = orb.baseY + Math.sin(time * 3) * 0.25;
                orb.mesh.rotation.y += delta * 1.5;

                // Check distance to player for pickup
                const dx = player.x - orb.mesh.position.x;
                const dz = player.z - orb.mesh.position.z;
                if (Math.sqrt(dx * dx + dz * dz) < 1.8) {
                    // Picked up!
                    orb.active = false;
                    orb.mesh.visible = false;
                    orb.respawnTimer = 15;

                    if (orb.type === 'health') {
                        player.health = Math.min(player.maxHealth, player.health + 35);
                        showCombatText('🧪 +35 HP RECOVERED!', 0x22c55e);
                    } else if (orb.type === 'mana') {
                        player.mana = player.maxMana;
                        showCombatText('✨ MANA SURGE FULL!', 0x38bdf8);
                    } else {
                        showCombatText('⚡ ATK BOOST ACTIVE!', 0xf59e0b);
                    }
                    updateHUD();
                }
            } else {
                orb.respawnTimer -= delta;
                if (orb.respawnTimer <= 0) {
                    orb.active = true;
                    orb.mesh.visible = true;
                }
            }
        });

        // 5. Dynamic Hazard Vents
        hazardVents.forEach(h => {
            h.timer += delta;
            if (h.timer > 4.5) {
                h.erupting = true;
                h.core.scale.set(1.4, 1.4, 1.4);
                h.core.material.opacity = 0.95;

                // Damage check if player inside
                const dx = player.x - h.x;
                const dz = player.z - h.z;
                if (Math.sqrt(dx * dx + dz * dz) < 1.8) {
                    damagePlayer(12);
                    showCombatText('🔥 VENT HAZARD -12', 0xef4444);
                }

                if (h.timer > 6.0) {
                    h.timer = 0;
                    h.erupting = false;
                    h.core.scale.set(1, 1, 1);
                    h.core.material.opacity = 0.65;
                }
            }
        });

        // 6. Active Projectiles Update
        for (let i = activeProjectiles.length - 1; i >= 0; i--) {
            const p = activeProjectiles[i];
            p.mesh.position.x += p.vx * delta;
            p.mesh.position.y += p.vy * delta;
            p.mesh.position.z += p.vz * delta;
            p.life -= delta;

            if (p.isParticle) {
                p.vy -= 18 * delta; // Gravity on sparks
            } else if (p.isHero) {
                // Check collision with monster
                const dx = enemy.x - p.mesh.position.x;
                const dz = enemy.z - p.mesh.position.z;
                if (Math.sqrt(dx * dx + dz * dz) < 2.5) {
                    // Hit Monster with Arcane Skill!
                    damageMonster(p.damage, true);
                    spawnHitSparks(enemy.x, enemy.y + 1.5, enemy.z, p.color);
                    screenShake3D(0.25);
                    p.life = 0;
                }
            }

            if (p.life <= 0) {
                scene.remove(p.mesh);
                activeProjectiles.splice(i, 1);
            }
        }

        // 7. Telegraph Rings
        for (let i = telegraphMeshes.length - 1; i >= 0; i--) {
            const t = telegraphMeshes[i];
            t.timer -= delta;
            const progress = 1 - (t.timer / t.maxTime);
            t.mesh.scale.set(progress, progress, progress);
            if (t.timer <= 0) {
                scene.remove(t.mesh);
                telegraphMeshes.splice(i, 1);
            }
        }

        // 8. Weather Particles
        particleSystems.forEach(ps => {
            const positions = ps.mesh.geometry.attributes.position.array;
            for (let i = 0; i < ps.velocities.length; i++) {
                positions[i * 3] += ps.velocities[i].vx * delta;
                positions[i * 3 + 1] += ps.velocities[i].vy * delta;
                positions[i * 3 + 2] += ps.velocities[i].vz * delta;

                if (positions[i * 3 + 1] < 0) {
                    positions[i * 3 + 1] = 18;
                }
            }
            ps.mesh.geometry.attributes.position.needsUpdate = true;
        });

        // 9. Camera Positioning & Shake
        let camTargetX = player.x;
        let camTargetY = player.y + 1.8;
        let camTargetZ = player.z;

        if (cameraMode === 'follow') {
            const camDist = cameraOrbit.distance;
            const camX = player.x + Math.sin(cameraOrbit.yaw) * Math.cos(cameraOrbit.pitch) * camDist;
            const camY = player.y + Math.sin(cameraOrbit.pitch) * camDist + 2.5;
            const camZ = player.z + Math.cos(cameraOrbit.yaw) * Math.cos(cameraOrbit.pitch) * camDist;

            camera.position.lerp(new THREE.Vector3(camX, camY, camZ), 0.12);
            camera.lookAt(camTargetX, camTargetY, camTargetZ);
        } else if (cameraMode === 'iso') {
            const isoX = player.x + 18;
            const isoY = player.y + 24;
            const isoZ = player.z + 18;
            camera.position.lerp(new THREE.Vector3(isoX, isoY, isoZ), 0.1);
            camera.lookAt(player.x, player.y + 1, player.z);
        } else if (cameraMode === 'cinematic') {
            // Close dramatic action angle
            const cinX = (player.x + enemy.x) / 2 + 12;
            const cinY = 6;
            const cinZ = (player.z + enemy.z) / 2 + 10;
            camera.position.lerp(new THREE.Vector3(cinX, cinY, cinZ), 0.08);
            camera.lookAt((player.x + enemy.x) / 2, 2.5, (player.z + enemy.z) / 2);
        }

        // Apply 3D Camera Shake
        if (shakeAmount > 0) {
            camera.position.x += (Math.random() - 0.5) * shakeAmount;
            camera.position.y += (Math.random() - 0.5) * shakeAmount;
            camera.position.z += (Math.random() - 0.5) * shakeAmount;
            shakeAmount = Math.max(0, shakeAmount - delta * 1.5);
        }

        // Render Frame
        renderer.render(scene, camera);
    }

    function onWindowResize() {
        if (!container || !renderer || !camera) return;
        const width = container.clientWidth;
        const height = container.clientHeight || 450;
        camera.aspect = width / height;
        camera.updateProjectionMatrix();
        renderer.setSize(width, height);
    }

    // ==================== 3D HUD OVERLAY ====================

    function createHUD() {
        const existingHUD = document.getElementById('arena3d-hud');
        if (existingHUD) existingHUD.remove();

        const hud = document.createElement('div');
        hud.id = 'arena3d-hud';
        hud.className = 'arena3d-hud';

        hud.innerHTML = `
            <!-- Top Boss Bar -->
            <div class="hud-boss-bar-wrap">
                <div class="hud-boss-info">
                    <span class="hud-boss-name">💀 ${enemy.name} ${enemy.isBoss ? '<span class="hud-boss-tag">BOSS</span>' : ''}</span>
                    <span class="hud-boss-hp-text"><span id="hud-enemy-hp">${enemy.health}</span> / ${enemy.maxHealth}</span>
                </div>
                <div class="hud-bar-track">
                    <div class="hud-bar-fill enemy-hp" id="hud-enemy-fill" style="width:100%"></div>
                </div>
            </div>

            <!-- Top Right Biome & Camera Selector -->
            <div class="hud-controls-toolbar">
                <div class="hud-biome-buttons">
                    <button type="button" class="btn-biome active" data-biome="forest" onclick="Arena3D.setBiome('forest')">🌲 Forest</button>
                    <button type="button" class="btn-biome" data-biome="cyber" onclick="Arena3D.setBiome('cyber')">⚡ Cyber</button>
                    <button type="button" class="btn-biome" data-biome="magma" onclick="Arena3D.setBiome('magma')">🔥 Magma</button>
                    <button type="button" class="btn-biome" data-biome="void" onclick="Arena3D.setBiome('void')">🌌 Void</button>
                </div>
                <button type="button" class="btn-cam-toggle" onclick="Arena3D.cycleCameraMode()" title="Toggle Camera Angle (V)">🎥 Cam</button>
                <button type="button" class="btn-fullscreen-toggle" onclick="Arena3D.toggleFullscreen()" title="Toggle Fullscreen 3D Arena">⛶ Expand</button>
            </div>

            <!-- Combo Counter Badge -->
            <div class="hud-combo-badge" id="hud-combo-badge" style="display:none;">
                <span class="combo-num" id="hud-combo-num">3x</span>
                <span class="combo-text">COMBO!</span>
            </div>

            <!-- Floating 3D Combat Messages Container -->
            <div class="hud-floating-text-container" id="hud-float-container"></div>

            <!-- Bottom Left Hero Vitals -->
            <div class="hud-hero-vitals">
                <div class="hero-vital-row">
                    <span class="vital-label">❤️ HP</span>
                    <div class="hud-bar-track small">
                        <div class="hud-bar-fill hero-hp" id="hud-hero-hp-fill" style="width:${Math.round(player.health / player.maxHealth * 100)}%"></div>
                    </div>
                    <span class="vital-val" id="hud-hero-hp-text">${player.health}/${player.maxHealth}</span>
                </div>
                <div class="hero-vital-row">
                    <span class="vital-label">⚡ STM</span>
                    <div class="hud-bar-track small">
                        <div class="hud-bar-fill hero-stamina" id="hud-hero-stm-fill" style="width:100%"></div>
                    </div>
                    <span class="vital-val" id="hud-hero-stm-text">100/100</span>
                </div>
                <div class="hero-vital-row">
                    <span class="vital-label">🔮 MP</span>
                    <div class="hud-bar-track small">
                        <div class="hud-bar-fill hero-mana" id="hud-hero-mp-fill" style="width:100%"></div>
                    </div>
                    <span class="vital-val" id="hud-hero-mp-text">100/100</span>
                </div>
            </div>

            <!-- Bottom Action Control Buttons for Click / Touch -->
            <div class="hud-action-bar">
                <button type="button" class="hud-action-btn btn-strike" onclick="Arena3D.heroAttack()" title="Attack / 3-Hit Combo (Left Click or J)">
                    <span class="act-icon">⚔️</span>
                    <span class="act-name">Strike [J]</span>
                </button>
                <button type="button" class="hud-action-btn btn-skill" onclick="Arena3D.heroSkill()" title="Arcane Skill (Right Click or K)">
                    <span class="act-icon">✨</span>
                    <span class="act-name">Arcane [K]</span>
                </button>
                <button type="button" class="hud-action-btn btn-guard" onmousedown="Arena3D.heroBlockStart()" onmouseup="Arena3D.heroBlockEnd()" ontouchstart="Arena3D.heroBlockStart()" ontouchend="Arena3D.heroBlockEnd()" title="Hold to Guard (E)">
                    <span class="act-icon">🛡️</span>
                    <span class="act-name">Guard [E]</span>
                </button>
                <button type="button" class="hud-action-btn btn-dodge" onclick="Arena3D.heroDodge()" title="Dodge Roll (Q)">
                    <span class="act-icon">💨</span>
                    <span class="act-name">Dodge [Q]</span>
                </button>
                <button type="button" class="hud-action-btn btn-jump" onclick="Arena3D.heroJump()" title="Jump (Space)">
                    <span class="act-icon">⏫</span>
                    <span class="act-name">Jump [Space]</span>
                </button>
            </div>

            <!-- Keybind Hints Footer -->
            <div class="hud-controls-helper">
                <span>[WASD] Move</span>
                <span>[Shift] Sprint</span>
                <span>[Space] Jump</span>
                <span>[Left Click / J] Strike</span>
                <span>[Right Click / K] Spell</span>
                <span>[E] Guard</span>
                <span>[Q] Dodge</span>
            </div>
        `;

        container.appendChild(hud);
    }

    function updateHUD() {
        const heroHpFill = document.getElementById('hud-hero-hp-fill');
        const heroHpText = document.getElementById('hud-hero-hp-text');
        const heroStmFill = document.getElementById('hud-hero-stm-fill');
        const heroStmText = document.getElementById('hud-hero-stm-text');
        const heroMpFill = document.getElementById('hud-hero-mp-fill');
        const heroMpText = document.getElementById('hud-hero-mp-text');

        const enemyHpFill = document.getElementById('hud-enemy-fill');
        const enemyHpText = document.getElementById('hud-enemy-hp');

        if (heroHpFill) heroHpFill.style.width = Math.max(0, Math.min(100, Math.round(player.health / player.maxHealth * 100))) + '%';
        if (heroHpText) heroHpText.textContent = `${player.health}/${player.maxHealth}`;

        if (heroStmFill) heroStmFill.style.width = Math.max(0, Math.min(100, Math.round(player.stamina / player.maxStamina * 100))) + '%';
        if (heroStmText) heroStmText.textContent = `${Math.round(player.stamina)}/${player.maxStamina}`;

        if (heroMpFill) heroMpFill.style.width = Math.max(0, Math.min(100, Math.round(player.mana / player.maxMana * 100))) + '%';
        if (heroMpText) heroMpText.textContent = `${Math.round(player.mana)}/${player.maxMana}`;

        if (enemyHpFill) enemyHpFill.style.width = Math.max(0, Math.min(100, Math.round(enemy.health / enemy.maxHealth * 100))) + '%';
        if (enemyHpText) enemyHpText.textContent = enemy.health;

        // Also update Navbar HP
        const navHp = document.getElementById('nav-hero-hp');
        if (navHp) navHp.textContent = player.health;
    }

    function showCombatText(text, colorHex) {
        const floatContainer = document.getElementById('hud-float-container');
        if (!floatContainer) return;

        const el = document.createElement('div');
        el.className = 'hud-floating-combat-text';
        el.textContent = text;
        el.style.color = '#' + colorHex.toString(16).padStart(6, '0');
        el.style.left = (40 + Math.random() * 20) + '%';
        el.style.top = (35 + Math.random() * 25) + '%';

        floatContainer.appendChild(el);
        setTimeout(() => el.remove(), 1200);
    }

    function showComboBadge(count) {
        const badge = document.getElementById('hud-combo-badge');
        const num = document.getElementById('hud-combo-num');
        if (badge && num) {
            num.textContent = count + 'x';
            badge.style.display = 'flex';
            badge.classList.remove('pulse');
            void badge.offsetWidth;
            badge.classList.add('pulse');
        }
    }

    function hideComboBadge() {
        const badge = document.getElementById('hud-combo-badge');
        if (badge) badge.style.display = 'none';
    }

    function toggleFullscreen() {
        if (!container) return;
        if (!document.fullscreenElement) {
            container.requestFullscreen().catch(err => {
                container.classList.toggle('arena-simulated-fullscreen');
                onWindowResize();
            });
        } else {
            document.exitFullscreen();
        }
    }

    // ==================== PUBLIC API ====================

    return {
        init: init,
        setBiome: setBiome,
        cycleCameraMode: cycleCameraMode,
        toggleFullscreen: toggleFullscreen,
        heroAttack: heroAttack,
        heroSkill: heroSkill,
        heroBlockStart: heroBlockStart,
        heroBlockEnd: heroBlockEnd,
        heroDodge: heroDodge,
        heroJump: heroJump,
        triggerUltimateSpell: triggerUltimateSpell,
        executePythonActions: executePythonActions,
        setPythonActionMode: (enabled) => { pythonActionMode = !!enabled; },
        damageMonster: damageMonster,
        damagePlayer: damagePlayer,
        getPlayerState: () => player,
        getEnemyState: () => enemy
    };
})();
