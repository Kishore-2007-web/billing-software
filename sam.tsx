import React, { createContext, useContext, useState, useEffect, ReactNode } from 'react';
import AsyncStorage from '@react-native-async-storage/async-storage';

interface LearningContextType {
  unlockedSectionIndex: number;
  streakCount: number;
  completeSection: (sectionIndex: number) => Promise<void>;
  incrementStreak: () => Promise<void>;
}

const LearningContext = createContext<LearningContextType | undefined>(undefined);

export function LearningProvider({ children }: { children: ReactNode }) {
  const [unlockedSectionIndex, setUnlockedSectionIndex] = useState<number>(1);
  const [streakCount, setStreakCount] = useState<number>(0);

  useEffect(() => {
    loadData();
  }, []);import React, { createContext, useContext, useState, useEffect, ReactNode } from 'react';
import AsyncStorage from '@react-native-async-storage/async-storage';

interface LearningContextType {
  unlockedSectionIndex: number;
  streakCount: number;
  completeSection: (sectionIndex: number) => Promise<void>;
  incrementStreak: () => Promise<void>;
}

const LearningContext = createContext<LearningContextType | undefined>(undefined);

export function LearningProvider({ children }: { children: ReactNode }) {
  const [unlockedSectionIndex, setUnlockedSectionIndex] = useState<number>(1);
  const [streakCount, setStreakCount] = useState<number>(0);

  useEffect(() => {
    loadData();
  }, []);

  const loadData = async () => {
    try {
      const storedIndex = await AsyncStorage.getItem('@unlocked_section');
      const storedStreak = await AsyncStorage.getItem('@streak_count');
      const lastStudyDate = await AsyncStorage.getItem('@last_study_date');

      if (storedIndex !== null) {
        setUnlockedSectionIndex(Math.max(1, parseInt(storedIndex, 10)));
      }
      
      if (storedStreak !== null && lastStudyDate !== null) {
        const today = new Date().toDateString();
        const last = new Date(lastStudyDate).toDateString();
        const yesterday = new Date(new Date().setDate(new Date().getDate() - 1)).toDateString();

        if (last === today) {
          // Already studied today
          setStreakCount(parseInt(storedStreak, 10));
        } else if (last === yesterday) {
          // Studied yesterday, streak is intact but not incremented yet today
          setStreakCount(parseInt(storedStreak, 10));
        } else {
          // Missed a day, streak broken
          setStreakCount(0);
          await AsyncStorage.setItem('@streak_count', '0');
        }
      }
    } catch (e) {
      console.error('Failed to load learning data', e);
    }
  };

  const completeSection = async (sectionIndex: number) => {
    try {
      if (sectionIndex >= unlockedSectionIndex) {
        const newIndex = sectionIndex + 1;
        setUnlockedSectionIndex(newIndex);
        await AsyncStorage.setItem('@unlocked_section', newIndex.toString());
      }
    } catch (e) {
      console.error('Failed to save unlocked section', e);
    }
  };

  const incrementStreak = async () => {
    try {
      const today = new Date().toDateString();
      setStreakCount(prev => {
        const newStreak = prev + 1;
        AsyncStorage.setItem('@streak_count', newStreak.toString());
        return newStreak;
      });
      await AsyncStorage.setItem('@last_study_date', today);
    } catch (e) {
      console.error('Failed to increment streak', e);
    }
  };

  return (
    <LearningContext.Provider value={{ unlockedSectionIndex, streakCount, completeSection, incrementStreak }}>
      {children}
    </LearningContext.Provider>
  );
}

export function useLearningContext() {
  const context = useContext(LearningContext);
  if (context === undefined) {
    throw new Error('useLearningContext must be used within a LearningProvider');
  }
  return context;
}

import React, { createContext, useContext, useState, useEffect, ReactNode } from 'react';
import AsyncStorage from '@react-native-async-storage/async-storage';

interface LearningContextType {
  unlockedSectionIndex: number;
  streakCount: number;
  completeSection: (sectionIndex: number) => Promise<void>;
  incrementStreak: () => Promise<void>;
}

const LearningContext = createContext<LearningContextType | undefined>(undefined);

export function LearningProvider({ children }: { children: ReactNode }) {
  const [unlockedSectionIndex, setUnlockedSectionIndex] = useState<number>(1);
  const [streakCount, setStreakCount] = useState<number>(0);

  useEffect(() => {
    loadData();
  }, []);

  const loadData = async () => {
    try {
      const storedIndex = await AsyncStorage.getItem('@unlocked_section');
      const storedStreak = await AsyncStorage.getItem('@streak_count');
      const lastStudyDate = await AsyncStorage.getItem('@last_study_date');

      if (storedIndex !== null) {
        setUnlockedSectionIndex(Math.max(1, parseInt(storedIndex, 10)));
      }
      
      if (storedStreak !== null && lastStudyDate !== null) {
        const today = new Date().toDateString();
        const last = new Date(lastStudyDate).toDateString();
        const yesterday = new Date(new Date().setDate(new Date().getDate() - 1)).toDateString();

        if (last === today) {
          // Already studied today
          setStreakCount(parseInt(storedStreak, 10));
        } else if (last === yesterday) {
          // Studied yesterday, streak is intact but not incremented yet today
          setStreakCount(parseInt(storedStreak, 10));
        } else {
          // Missed a day, streak broken
          setStreakCount(0);
          await AsyncStorage.setItem('@streak_count', '0');
        }
      }
    } catch (e) {
      console.error('Failed to load learning data', e);
    }
  };

  const completeSection = async (sectionIndex: number) => {
    try {
      if (sectionIndex >= unlockedSectionIndex) {
        const newIndex = sectionIndex + 1;
        setUnlockedSectionIndex(newIndex);
        await AsyncStorage.setItem('@unlocked_section', newIndex.toString());
      }
    } catch (e) {
      console.error('Failed to save unlocked section', e);
    }
  };

  const incrementStreak = async () => {
    try {
      const today = new Date().toDateString();
      setStreakCount(prev => {
        const newStreak = prev + 1;
        AsyncStorage.setItem('@streak_count', newStreak.toString());
        return newStreak;
      });
      await AsyncStorage.setItem('@last_study_date', today);
    } catch (e) {
      console.error('Failed to increment streak', e);
    }
  };

  return (
    <LearningContext.Provider value={{ unlockedSectionIndex, streakCount, completeSection, incrementStreak }}>
      {children}
    </LearningContext.Provider>
  );
}

export function useLearningContext() {
  const context = useContext(LearningContext);
  if (context === undefined) {
    throw new Error('useLearningContext must be used within a LearningProvider');
  }
  return context;
}

  const loadData = async () => {
    try {
      const storedIndex = await AsyncStorage.getItem('@unlocked_section');
      const storedStreak = await AsyncStorage.getItem('@streak_count');
      const lastStudyDate = await AsyncStorage.getItem('@last_study_date');

      if (storedIndex !== null) {
        setUnlockedSectionIndex(Math.max(1, parseInt(storedIndex, 10)));
      }
      
      if (storedStreak !== null && lastStudyDate !== null) {
        const today = new Date().toDateString();
        const last = new Date(lastStudyDate).toDateString();
        const yesterday = new Date(new Date().setDate(new Date().getDate() - 1)).toDateString();

        if (last === today) {
          // Already studied today
          setStreakCount(parseInt(storedStreak, 10));
        } else if (last === yesterday) {
          // Studied yesterday, streak is intact but not incremented yet today
          setStreakCount(parseInt(storedStreak, 10));
        } else {
          // Missed a day, streak broken
          setStreakCount(0);
          await AsyncStorage.setItem('@streak_count', '0');
        }
      }
    } catch (e) {
      console.error('Failed to load learning data', e);
    }
  };

  const completeSection = async (sectionIndex: number) => {
    try {
      if (sectionIndex >= unlockedSectionIndex) {
        const newIndex = sectionIndex + 1;
        setUnlockedSectionIndex(newIndex);
        await AsyncStorage.setItem('@unlocked_section', newIndex.toString());
      }
    } catch (e) {
      console.error('Failed to save unlocked section', e);
    }
  };

  const incrementStreak = async () => {
    try {
      const today = new Date().toDateString();
      setStreakCount(prev => {
        const newStreak = prev + 1;
        AsyncStorage.setItem('@streak_count', newStreak.toString());
        return newStreak;
      });
      await AsyncStorage.setItem('@last_study_date', today);
    } catch (e) {
      console.error('Failed to increment streak', e);
    }
  };

  return (
    <LearningContext.Provider value={{ unlockedSectionIndex, streakCount, completeSection, incrementStreak }}>
      {children}
    </LearningContext.Provider>
  );
}import React, { createContext, useContext, useState, useEffect, ReactNode } from 'react';
import AsyncStorage from '@react-native-async-storage/async-storage';

interface LearningContextType {
  unlockedSectionIndex: number;
  streakCount: number;
  completeSection: (sectionIndex: number) => Promise<void>;
  incrementStreak: () => Promise<void>;
}

const LearningContext = createContext<LearningContextType | undefined>(undefined);

export function LearningProvider({ children }: { children: ReactNode }) {
  const [unlockedSectionIndex, setUnlockedSectionIndex] = useState<number>(1);
  const [streakCount, setStreakCount] = useState<number>(0);

  useEffect(() => {
    loadData();
  }, []);

  const loadData = async () => {
    try {
      const storedIndex = await AsyncStorage.getItem('@unlocked_section');
      const storedStreak = await AsyncStorage.getItem('@streak_count');
      const lastStudyDate = await AsyncStorage.getItem('@last_study_date');

      if (storedIndex !== null) {
        setUnlockedSectionIndex(Math.max(1, parseInt(storedIndex, 10)));
      }
      
      if (storedStreak !== null && lastStudyDate !== null) {
        const today = new Date().toDateString();
        const last = new Date(lastStudyDate).toDateString();
        const yesterday = new Date(new Date().setDate(new Date().getDate() - 1)).toDateString();

        if (last === today) {
          // Already studied today
          setStreakCount(parseInt(storedStreak, 10));
        } else if (last === yesterday) {
          // Studied yesterday, streak is intact but not incremented yet today
          setStreakCount(parseInt(storedStreak, 10));
        } else {
          // Missed a day, streak broken
          setStreakCount(0);
          await AsyncStorage.setItem('@streak_count', '0');
        }
      }
    } catch (e) {
      console.error('Failed to load learning data', e);
    }
  };

  const completeSection = async (sectionIndex: number) => {
    try {
      if (sectionIndex >= unlockedSectionIndex) {
        const newIndex = sectionIndex + 1;
        setUnlockedSectionIndex(newIndex);
        await AsyncStorage.setItem('@unlocked_section', newIndex.toString());
      }
    } catch (e) {
      console.error('Failed to save unlocked section', e);
    }
  };

  const incrementStreak = async () => {
    try {
      const today = new Date().toDateString();
      setStreakCount(prev => {
        const newStreak = prev + 1;
        AsyncStorage.setItem('@streak_count', newStreak.toString());
        return newStreak;
      });
      await AsyncStorage.setItem('@last_study_date', today);
    } catch (e) {
      console.error('Failed to increment streak', e);
    }
  };

  return (
    <LearningContext.Provider value={{ unlockedSectionIndex, streakCount, completeSection, incrementStreak }}>
      {children}
    </LearningContext.Provider>
  );
}

export function useLearningContext() {
  const context = useContext(LearningContext);
  if (context === undefined) {
    throw new Error('useLearningContext must be used within a LearningProvider');
  }
  return context;
}


export function useLearningContext() {
  const context = useContext(LearningContext);
  if (context === undefined) {
    throw new Error('useLearningContext must be used within a LearningProvider');
  }
  return context;
}
