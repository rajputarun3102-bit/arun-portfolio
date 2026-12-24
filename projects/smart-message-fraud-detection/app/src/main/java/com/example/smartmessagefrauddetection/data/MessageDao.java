package com.example.smartmessagefrauddetection.data;

import androidx.lifecycle.LiveData;
import androidx.room.Dao;
import androidx.room.Insert;
import androidx.room.Query;
import com.example.smartmessagefrauddetection.model.MessageResult;
import java.util.List;

@Dao
public interface MessageDao {
    @Insert
    void insert(MessageResult result);

    @Query("SELECT * FROM message_history ORDER BY timestamp DESC")
    LiveData<List<MessageResult>> getAllHistory();

    @Query("DELETE FROM message_history")
    void deleteAll();
}
