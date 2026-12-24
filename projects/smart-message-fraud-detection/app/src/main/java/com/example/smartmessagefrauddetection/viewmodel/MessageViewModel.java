package com.example.smartmessagefrauddetection.viewmodel;

import android.app.Application;
import androidx.annotation.NonNull;
import androidx.lifecycle.AndroidViewModel;
import androidx.lifecycle.LiveData;
import androidx.lifecycle.MutableLiveData;
import com.example.smartmessagefrauddetection.data.AppDatabase;
import com.example.smartmessagefrauddetection.data.MessageDao;
import com.example.smartmessagefrauddetection.model.MessageResult;
import com.example.smartmessagefrauddetection.utils.FraudDetector;
import java.util.List;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;

public class MessageViewModel extends AndroidViewModel {
    private final MessageDao messageDao;
    private final LiveData<List<MessageResult>> allHistory;
    private final MutableLiveData<MessageResult> currentResult = new MutableLiveData<>();
    private final ExecutorService executorService = Executors.newSingleThreadExecutor();

    public MessageViewModel(@NonNull Application application) {
        super(application);
        AppDatabase db = AppDatabase.getDatabase(application);
        messageDao = db.messageDao();
        allHistory = messageDao.getAllHistory();
    }

    public LiveData<List<MessageResult>> getAllHistory() {
        return allHistory;
    }

    public LiveData<MessageResult> getCurrentResult() {
        return currentResult;
    }

    public void analyzeMessage(String text) {
        // Run analysis and DB insertion in background
        executorService.execute(() -> {
            MessageResult result = FraudDetector.analyze(text);
            messageDao.insert(result);
            currentResult.postValue(result);
        });
    }
}
